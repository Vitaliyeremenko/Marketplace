export interface CreateNotificationDto {
  userId: string;
  type?: 'EMAIL' | 'SMS' | 'PUSH';
  subject: string;
  message: string;
}
