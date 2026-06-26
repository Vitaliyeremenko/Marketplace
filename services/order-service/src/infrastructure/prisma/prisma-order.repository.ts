import { Injectable } from '@nestjs/common';
import {
  Order as PrismaOrderModel,
  OutboxMessage as PrismaOutboxMessageModel,
  Prisma
} from '@prisma/client';
import { randomUUID } from 'crypto';
import {
  Order,
  OrderItem,
  OrderStatus,
  PaymentDetails
} from '../../domain/entities/order.entity';
import { PrismaService } from './prisma.service';

export interface CreateOutboxMessageInput {
  aggregateId: string;
  type: string;
  routingKey: string;
  payload: Prisma.InputJsonValue;
}

export interface OutboxMessage {
  id: string;
  aggregateId: string;
  type: string;
  routingKey: string;
  payload: unknown;
  status: string;
  attempts: number;
  lastError?: string;
  createdAt: string;
  publishedAt?: string;
}

@Injectable()
export class PrismaOrderRepository {
  constructor(private readonly prisma: PrismaService) {}

  async saveWithOutbox(
    order: Order,
    outboxMessage: CreateOutboxMessageInput
  ): Promise<void> {
    await this.prisma.$transaction(async (transaction) => {
      await transaction.order.upsert({
        where: {
          id: order.id
        },
        create: this.toCreateInput(order),
        update: this.toUpdateInput(order)
      });

      await transaction.outboxMessage.create({
        data: {
          id: randomUUID(),
          aggregateId: outboxMessage.aggregateId,
          type: outboxMessage.type,
          routingKey: outboxMessage.routingKey,
          payload: outboxMessage.payload
        }
      });
    });
  }

  async save(order: Order): Promise<void> {
    await this.prisma.order.upsert({
      where: {
        id: order.id
      },
      create: this.toCreateInput(order),
      update: this.toUpdateInput(order)
    });
  }

  async findPendingOutboxMessages(limit = 20): Promise<OutboxMessage[]> {
    const rows = await this.prisma.outboxMessage.findMany({
      where: {
        status: {
          in: ['PENDING', 'FAILED']
        }
      },
      orderBy: {
        createdAt: 'asc'
      },
      take: limit
    });

    return rows.map((row) => this.toOutbox(row));
  }

  async markOutboxPublished(id: string): Promise<void> {
    await this.prisma.outboxMessage.update({
      where: {
        id
      },
      data: {
        status: 'PUBLISHED',
        publishedAt: new Date(),
        lastError: null
      }
    });
  }

  async markOutboxFailed(id: string, error: string): Promise<void> {
    await this.prisma.outboxMessage.update({
      where: {
        id
      },
      data: {
        status: 'FAILED',
        attempts: {
          increment: 1
        },
        lastError: error
      }
    });
  }

  async findAll(): Promise<Order[]> {
    const rows = await this.prisma.order.findMany({
      orderBy: {
        createdAt: 'desc'
      }
    });

    return rows.map((row) => this.toDomain(row));
  }

  async findById(id: string): Promise<Order | null> {
    const row = await this.prisma.order.findUnique({
      where: {
        id
      }
    });

    return row ? this.toDomain(row) : null;
  }

  private toDomain(row: PrismaOrderModel): Order {
    return Order.restore({
      id: row.id,
      userId: row.userId,
      status: row.status as OrderStatus,
      items: row.items as unknown as OrderItem[],
      totalAmount: row.totalAmount.toNumber(),
      currency: row.currency,
      payment: row.payment ? (row.payment as unknown as PaymentDetails) : undefined,
      createdAt: row.createdAt.toISOString()
    });
  }

  private toCreateInput(order: Order): Prisma.OrderCreateInput {
    return {
      id: order.id,
      userId: order.userId,
      status: order.status,
      items: order.items as unknown as Prisma.InputJsonValue,
      totalAmount: new Prisma.Decimal(order.totalAmount),
      currency: order.currency,
      payment: order.payment as unknown as Prisma.InputJsonValue | undefined,
      createdAt: new Date(order.createdAt)
    };
  }

  private toUpdateInput(order: Order): Prisma.OrderUpdateInput {
    return {
      status: order.status,
      items: order.items as unknown as Prisma.InputJsonValue,
      totalAmount: new Prisma.Decimal(order.totalAmount),
      currency: order.currency,
      payment: order.payment as unknown as Prisma.InputJsonValue | undefined
    };
  }

  private toOutbox(row: PrismaOutboxMessageModel): OutboxMessage {
    return {
      id: row.id,
      aggregateId: row.aggregateId,
      type: row.type,
      routingKey: row.routingKey,
      payload: row.payload,
      status: row.status,
      attempts: row.attempts,
      lastError: row.lastError ?? undefined,
      createdAt: row.createdAt.toISOString(),
      publishedAt: row.publishedAt?.toISOString()
    };
  }
}
