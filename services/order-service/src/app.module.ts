import { Module } from '@nestjs/common';
import { OrdersController } from './api/orders.controller';
import { OutboxPublisherService } from './application/outbox-publisher.service';
import { OrdersService } from './application/orders.service';
import { PrismaOrderRepository } from './infrastructure/prisma/prisma-order.repository';
import { PrismaService } from './infrastructure/prisma/prisma.service';
import { RabbitMqService } from './infrastructure/rabbitmq/rabbitmq.service';

@Module({
  controllers: [OrdersController],
  providers: [
    OrdersService,
    OutboxPublisherService,
    PrismaService,
    PrismaOrderRepository,
    RabbitMqService
  ]
})
export class AppModule {}
