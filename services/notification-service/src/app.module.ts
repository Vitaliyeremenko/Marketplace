import { Module } from '@nestjs/common';
import { NotificationsController } from './api/notifications.controller';
import { NotificationsService } from './application/notifications.service';
import { PrismaNotificationRepository } from './infrastructure/prisma/prisma-notification.repository';
import { PrismaService } from './infrastructure/prisma/prisma.service';
import { EmailService } from './infrastructure/email/email.service';
import { RabbitMqService } from './infrastructure/rabbitmq/rabbitmq.service';

@Module({
  controllers: [NotificationsController],
  providers: [
    NotificationsService,
    EmailService,
    PrismaService,
    PrismaNotificationRepository,
    RabbitMqService
  ]
})
export class AppModule {}
