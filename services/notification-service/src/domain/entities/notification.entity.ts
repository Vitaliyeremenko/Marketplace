import { randomUUID } from 'crypto';

export type NotificationType = 'EMAIL' | 'SMS' | 'PUSH';
export type NotificationStatus = 'SENT';

interface CreateNotificationInput {
  userId: string;
  type: NotificationType;
  subject: string;
  message: string;
}

interface RestoreNotificationInput {
  id: string;
  userId: string;
  type: NotificationType;
  status: NotificationStatus;
  subject: string;
  message: string;
  sentAt: string;
}

export class Notification {
  private constructor(
    public readonly id: string,
    public readonly userId: string,
    public readonly type: NotificationType,
    public readonly status: NotificationStatus,
    public readonly subject: string,
    public readonly message: string,
    public readonly sentAt: string
  ) {}

  static create(input: CreateNotificationInput): Notification {
    return new Notification(
      randomUUID(),
      input.userId,
      input.type,
      'SENT',
      input.subject,
      input.message,
      new Date().toISOString()
    );
  }

  static restore(input: RestoreNotificationInput): Notification {
    return new Notification(
      input.id,
      input.userId,
      input.type,
      input.status,
      input.subject,
      input.message,
      input.sentAt
    );
  }
}
