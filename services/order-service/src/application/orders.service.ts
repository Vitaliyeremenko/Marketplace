import {
  Injectable,
  Logger,
  NotFoundException,
  OnModuleInit
} from '@nestjs/common';
import { randomUUID } from 'crypto';
import { CreateOrderDto } from '../api/dto/create-order.dto';
import { Order, PaymentDetails } from '../domain/entities/order.entity';
import { Prisma } from '@prisma/client';
import { PrismaOrderRepository } from '../infrastructure/prisma/prisma-order.repository';
import { RabbitMqService } from '../infrastructure/rabbitmq/rabbitmq.service';

@Injectable()
export class OrdersService implements OnModuleInit {
  private readonly logger = new Logger(OrdersService.name);

  constructor(
    private readonly orderRepository: PrismaOrderRepository,
    private readonly rabbitMqService: RabbitMqService
  ) {}

  async onModuleInit(): Promise<void> {
    await this.rabbitMqService.consumePaymentResults((payment) =>
      this.handlePaymentResult(payment)
    );
  }

  async create(input: CreateOrderDto): Promise<Order> {
    const order = Order.createPending({
      userId: input.userId,
      items: input.items,
      totalAmount: this.calculateTotalAmount(input)
    });

    const eventId = randomUUID();
    const event = {
      metadata: {
        eventId,
        eventType: 'OrderCreated',
        aggregateId: order.id,
        occurredAt: new Date().toISOString(),
        correlationId: eventId
      },
      data: {
        orderId: order.id,
        userId: order.userId,
        items: order.items,
        totalAmount: order.totalAmount,
        currency: order.currency,
        createdAt: order.createdAt
      }
    };

    await this.orderRepository.saveWithOutbox(order, {
      aggregateId: order.id,
      type: 'OrderCreated',
      routingKey: 'order.created',
      payload: event as unknown as Prisma.InputJsonValue
    });

    this.logger.log(
      `Created order ${order.id} with status ${order.status}; stored OrderCreated in outbox`
    );

    return order;
  }

  async findAll(): Promise<Order[]> {
    return this.orderRepository.findAll();
  }

  async findOne(id: string): Promise<Order> {
    const order = await this.orderRepository.findById(id);

    if (!order) {
      throw new NotFoundException(`Order ${id} was not found`);
    }

    return order;
  }

  private calculateTotalAmount(input: CreateOrderDto): number {
    return input.items.reduce((sum, item) => sum + item.quantity * 10, 0);
  }

  private async handlePaymentResult(payment: PaymentDetails): Promise<void> {
    const order = await this.orderRepository.findById(payment.orderId);

    if (!order) {
      this.logger.warn(
        `Received ${payment.status} for unknown order ${payment.orderId}`
      );
      return;
    }

    order.applyPaymentResult(payment);
    await this.orderRepository.save(order);
    this.logger.log(
      `Consumed payment ${payment.paymentId} with status ${payment.status}; order ${order.id} is now ${order.status}`
    );
  }
}
