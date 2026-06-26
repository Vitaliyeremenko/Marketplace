import {
  Injectable,
  Logger,
  OnModuleDestroy,
  OnModuleInit
} from '@nestjs/common';
import * as amqp from 'amqplib';
import { Channel, ChannelModel, ConsumeMessage } from 'amqplib';
import { OrderItem, PaymentDetails } from '../../domain/entities/order.entity';

const EXCHANGE = 'orderplatform.events';
const PAYMENT_ORDER_CREATED_QUEUE = 'payment-service.order-created';
const PAYMENT_ORDER_CREATED_DLQ = 'payment-service.order-created.dlq';
const PAYMENT_ORDER_CREATED_DEAD_ROUTING_KEY = 'order.created.dead';
const PAYMENT_RESULTS_QUEUE = 'order-service.payment-results';
const CONNECT_RETRIES = 30;
const CONNECT_RETRY_DELAY_MS = 2000;

export interface OrderCreatedEvent {
  orderId: string;
  userId: string;
  items: OrderItem[];
  totalAmount: number;
  currency: string;
  createdAt: string;
}

@Injectable()
export class RabbitMqService implements OnModuleInit, OnModuleDestroy {
  private readonly logger = new Logger(RabbitMqService.name);
  private connection: ChannelModel | undefined;
  private channel: Channel | undefined;
  private connectPromise: Promise<void> | undefined;
  private reconnectTimer: NodeJS.Timeout | undefined;
  private isShuttingDown = false;
  private paymentResultHandler:
    | ((payment: PaymentDetails) => Promise<void>)
    | undefined;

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

  async publishOrderCreated(event: OrderCreatedEvent): Promise<void> {
    await this.publish('order.created', event);
    this.logger.log(`Published order.created for order ${event.orderId}`);
  }

  async publish(routingKey: string, payload: unknown): Promise<void> {
    const channel = await this.getChannel();

    try {
      channel.publish(
        EXCHANGE,
        routingKey,
        Buffer.from(JSON.stringify(payload)),
        {
          contentType: 'application/json',
          persistent: true
        }
      );
    } catch (error) {
      this.handleDisconnect('publish failed');
      throw error;
    }
  }

  async consumePaymentResults(
    handler: (payment: PaymentDetails) => Promise<void>
  ): Promise<void> {
    this.paymentResultHandler = handler;
    await this.setupPaymentResultConsumer(handler);
  }

  private async setupPaymentResultConsumer(
    handler: (payment: PaymentDetails) => Promise<void>
  ): Promise<void> {
    const channel = await this.getChannel();
    await channel.assertQueue(PAYMENT_RESULTS_QUEUE, { durable: true });
    await channel.bindQueue(PAYMENT_RESULTS_QUEUE, EXCHANGE, 'payment.succeeded');
    await channel.bindQueue(PAYMENT_RESULTS_QUEUE, EXCHANGE, 'payment.failed');

    await channel.consume(PAYMENT_RESULTS_QUEUE, async (message) => {
      if (!message) {
        return;
      }

      try {
        const event = this.parseMessage<{ data?: PaymentDetails } & PaymentDetails>(
          message
        );
        const payment = event.data ?? event;
        await handler(payment);
        channel.ack(message);
      } catch (error) {
        const details = error instanceof Error ? error.message : String(error);
        this.logger.error(`Failed to process payment result: ${details}`);
        channel.nack(message, false, false);
      }
    });
    this.logger.log(`Consuming payment results from ${PAYMENT_RESULTS_QUEUE}`);
  }

  private async getChannel(): Promise<Channel> {
    await this.connect();

    if (!this.channel) {
      throw new Error('RabbitMQ channel is not available');
    }

    return this.channel;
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
    await this.assertTopology(this.channel);
    this.logger.log(`Connected to RabbitMQ exchange ${EXCHANGE}`);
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

      if (this.paymentResultHandler) {
        await this.setupPaymentResultConsumer(this.paymentResultHandler);
      }

      this.logger.log('RabbitMQ reconnected');
    } catch (error) {
      const details = error instanceof Error ? error.message : String(error);
      this.logger.warn(`RabbitMQ reconnect failed: ${details}`);
      this.handleDisconnect('reconnect failed');
    }
  }

  private async assertTopology(channel: Channel): Promise<void> {
    await channel.assertQueue(PAYMENT_ORDER_CREATED_DLQ, { durable: true });
    await channel.bindQueue(
      PAYMENT_ORDER_CREATED_DLQ,
      EXCHANGE,
      PAYMENT_ORDER_CREATED_DEAD_ROUTING_KEY
    );

    await channel.assertQueue(PAYMENT_ORDER_CREATED_QUEUE, {
      durable: true,
      arguments: {
        'x-dead-letter-exchange': EXCHANGE,
        'x-dead-letter-routing-key': PAYMENT_ORDER_CREATED_DEAD_ROUTING_KEY
      }
    });
    await channel.bindQueue(
      PAYMENT_ORDER_CREATED_QUEUE,
      EXCHANGE,
      'order.created'
    );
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

  private parseMessage<T>(message: ConsumeMessage): T {
    return JSON.parse(message.content.toString()) as T;
  }
}
