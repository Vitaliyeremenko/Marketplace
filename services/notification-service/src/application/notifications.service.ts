import { Injectable, Logger, NotFoundException } from '@nestjs/common';
import { CreateNotificationDto } from '../api/dto/create-notification.dto';
import { Notification } from '../domain/entities/notification.entity';
import { EmailService } from '../infrastructure/email/email.service';
import { PrismaNotificationRepository } from '../infrastructure/prisma/prisma-notification.repository';

@Injectable()
export class NotificationsService {
  private readonly logger = new Logger(NotificationsService.name);

  constructor(
    private readonly notificationRepository: PrismaNotificationRepository,
    private readonly emailService: EmailService
  ) {}

  async send(input: CreateNotificationDto): Promise<Notification> {
    const notification = Notification.create({
      userId: input.userId,
      type: input.type ?? 'EMAIL',
      subject: input.subject,
      message: input.message
    });

    await this.notificationRepository.save(notification);

    if (notification.type === 'EMAIL') {
      await this.emailService.send({
        subject: notification.subject,
        text: notification.message
      });
    }

    this.logger.log(
      `Sent ${notification.type} notification ${notification.id} to user ${notification.userId}`
    );

    return notification;
  }

  async findAll(): Promise<Notification[]> {
    return this.notificationRepository.findAll();
  }

  async findOne(id: string): Promise<Notification> {
    const notification = await this.notificationRepository.findById(id);

    if (!notification) {
      throw new NotFoundException(`Notification ${id} was not found`);
    }

    return notification;
  }
}
