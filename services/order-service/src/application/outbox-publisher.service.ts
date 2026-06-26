import {
  Injectable,
  Logger,
  OnModuleDestroy,
  OnModuleInit
} from '@nestjs/common';
import { PrismaOrderRepository } from '../infrastructure/prisma/prisma-order.repository';
import { RabbitMqService } from '../infrastructure/rabbitmq/rabbitmq.service';

@Injectable()
export class OutboxPublisherService implements OnModuleInit, OnModuleDestroy {
  private readonly logger = new Logger(OutboxPublisherService.name);
  private interval: NodeJS.Timeout | undefined;
  private isPublishing = false;

  constructor(
    private readonly orderRepository: PrismaOrderRepository,
    private readonly rabbitMqService: RabbitMqService
  ) {}

  onModuleInit(): void {
    this.interval = setInterval(() => {
      void this.publishPendingMessages();
    }, 2000);
    void this.publishPendingMessages();
  }

  onModuleDestroy(): void {
    if (this.interval) {
      clearInterval(this.interval);
    }
  }

  private async publishPendingMessages(): Promise<void> {
    if (this.isPublishing) {
      return;
    }

    this.isPublishing = true;

    try {
      const messages = await this.orderRepository.findPendingOutboxMessages();

      for (const message of messages) {
        try {
          await this.rabbitMqService.publish(
            message.routingKey,
            message.payload
          );
          await this.orderRepository.markOutboxPublished(message.id);
          this.logger.log(
            `Published outbox message ${message.id} with routing key ${message.routingKey}`
          );
        } catch (error) {
          const details = error instanceof Error ? error.message : String(error);
          await this.orderRepository.markOutboxFailed(message.id, details);
          this.logger.warn(
            `Failed to publish outbox message ${message.id}: ${details}`
          );
        }
      }
    } finally {
      this.isPublishing = false;
    }
  }
}
