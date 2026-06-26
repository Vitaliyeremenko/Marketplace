import { Injectable } from '@nestjs/common';
import { Notification as PrismaNotificationModel } from '@prisma/client';
import {
  Notification,
  NotificationStatus,
  NotificationType
} from '../../domain/entities/notification.entity';
import { PrismaService } from './prisma.service';

@Injectable()
export class PrismaNotificationRepository {
  constructor(private readonly prisma: PrismaService) {}

  async save(notification: Notification): Promise<void> {
    await this.prisma.notification.create({
      data: {
        id: notification.id,
        userId: notification.userId,
        type: notification.type,
        status: notification.status,
        subject: notification.subject,
        message: notification.message,
        sentAt: new Date(notification.sentAt)
      }
    });
  }

  async findAll(): Promise<Notification[]> {
    const rows = await this.prisma.notification.findMany({
      orderBy: {
        sentAt: 'desc'
      }
    });

    return rows.map((row) => this.toDomain(row));
  }

  async findById(id: string): Promise<Notification | null> {
    const row = await this.prisma.notification.findUnique({
      where: {
        id
      }
    });

    return row ? this.toDomain(row) : null;
  }

  private toDomain(row: PrismaNotificationModel): Notification {
    return Notification.restore({
      id: row.id,
      userId: row.userId,
      type: row.type as NotificationType,
      status: row.status as NotificationStatus,
      subject: row.subject,
      message: row.message,
      sentAt: row.sentAt.toISOString()
    });
  }
}
