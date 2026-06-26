import {
  Injectable,
  Logger,
  OnModuleDestroy,
  OnModuleInit
} from '@nestjs/common';
import * as amqp from 'amqplib';
import { Channel, ChannelModel, ConsumeMessage } from 'amqplib';
import { NotificationsService } from '../../application/notifications.service';

const EXCHANGE = 'orderplatform.events';
const PAYMENT_RESULTS_QUEUE = 'notification-service.payment-results';
const CONNECT_RETRIES = 30;
const CONNECT_RETRY_DELAY_MS = 2000;

interface PaymentResultEvent {
  paymentId: string;
  orderId: string;
  userId: string;
  status: 'SUCCEEDED' | 'FAILED';
  amount: number;
  currency: string;
  processedAt: string;
}

@Injectable()
export class RabbitMqService implements OnModuleInit, OnModuleDestroy {
  private readonly logger = new Logger(RabbitMqService.name);
  private connection: ChannelModel | undefined;
  private channel: Channel | undefined;
  private connectPromise: Promise<void> | undefined;
  private reconnectTimer: NodeJS.Timeout | undefined;
  private isShuttingDown = false;

  constructor(private readonly notificationsService: NotificationsService) {}

  async onModuleInit(): Promise<void> {
    await this.connect();
  }

  async onModuleDestroy(): Promise<void> {
    this.isShuttingDown = true;
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
    }
    await this.channel?.close();
    await this.connection?.close();
  }

  private async connect(): Promise<void> {
    if (this.channel) {
      return;
    }

    if (!this.connectPromise) {
      this.connectPromise = this.openConnection();
    }

    try {
      await this.connectPromise;
    } catch (error) {
      this.connectPromise = undefined;
      throw error;
    }
  }

  private async openConnection(): Promise<void> {
    const url =
      process.env.RABBITMQ_URL ?? 'amqp://orderplatform:orderplatform@localhost:5672';
    this.connection = await this.connectWithRetry(url);
    this.connection.on('close', () => this.handleDisconnect('connection closed'));
    this.connection.on('error', (error) => {
      this.logger.warn(`RabbitMQ connection error: ${error.message}`);
    });

    this.channel = await this.connection.createChannel();
    this.channel.on('close', () => this.handleDisconnect('channel closed'));
    this.channel.on('error', (error) => {
      this.logger.warn(`RabbitMQ channel error: ${error.message}`);
    });

    await this.channel.assertExchange(EXCHANGE, 'topic', { durable: true });
    await this.channel.assertQueue(PAYMENT_RESULTS_QUEUE, { durable: true });
    await this.channel.bindQueue(
      PAYMENT_RESULTS_QUEUE,
      EXCHANGE,
      'payment.succeeded'
    );
    await this.channel.bindQueue(
      PAYMENT_RESULTS_QUEUE,
      EXCHANGE,
      'payment.failed'
    );
    await this.channel.consume(PAYMENT_RESULTS_QUEUE, (message) =>
      this.handlePaymentResult(message)
    );
    this.logger.log(`Consuming payment results from ${PAYMENT_RESULTS_QUEUE}`);
  }

  private handleDisconnect(reason: string): void {
    if (this.isShuttingDown) {
      return;
    }

    this.logger.warn(`RabbitMQ disconnected: ${reason}`);
    this.channel = undefined;
    this.connection = undefined;
    this.connectPromise = undefined;

    if (this.reconnectTimer) {
      return;
    }

    this.reconnectTimer = setTimeout(() => {
      this.reconnectTimer = undefined;
      void this.reconnect();
    }, CONNECT_RETRY_DELAY_MS);
  }

  private async reconnect(): Promise<void> {
    try {
      await this.connect();
      this.logger.log('RabbitMQ reconnected');
    } catch (error) {
      const details = error instanceof Error ? error.message : String(error);
      this.logger.warn(`RabbitMQ reconnect failed: ${details}`);
      this.handleDisconnect('reconnect failed');
    }
  }

  private async handlePaymentResult(message: ConsumeMessage | null): Promise<void> {
    if (!message || !this.channel) {
      return;
    }

    try {
      const payload = JSON.parse(message.content.toString()) as
        | { data: PaymentResultEvent }
        | PaymentResultEvent;
      const event = 'data' in payload ? payload.data : payload;

      if (event.status !== 'SUCCEEDED') {
        this.logger.log(
          `Skipping email notification for failed payment ${event.paymentId}`
        );
        this.channel.ack(message);
        return;
      }

      await this.notificationsService.send({
        userId: event.userId,
        type: 'EMAIL',
        subject: 'Order paid',
        message: `Payment ${event.paymentId} for order ${event.orderId} succeeded.`
      });
      this.logger.log(
        `Created email notification for paid order ${event.orderId}`
      );
      this.channel.ack(message);
    } catch (error) {
      const details = error instanceof Error ? error.message : String(error);
      this.logger.error(`Failed to process payment result: ${details}`);
      this.channel.nack(message, false, false);
    }
  }

  private async connectWithRetry(url: string): Promise<ChannelModel> {
    let lastError: unknown;

    for (let attempt = 1; attempt <= CONNECT_RETRIES; attempt += 1) {
      try {
        return await amqp.connect(url);
      } catch (error) {
        lastError = error;
        const details = error instanceof Error ? error.message : String(error);
        this.logger.warn(
          `RabbitMQ connection attempt ${attempt}/${CONNECT_RETRIES} failed: ${details}`
        );
        await this.sleep(CONNECT_RETRY_DELAY_MS);
      }
    }

    throw lastError;
  }

  private sleep(milliseconds: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, milliseconds));
  }
}
