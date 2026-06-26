import { Body, Controller, Get, Param, Post } from '@nestjs/common';
import { NotificationsService } from '../application/notifications.service';
import { CreateNotificationDto } from './dto/create-notification.dto';

@Controller()
export class NotificationsController {
  constructor(private readonly notificationsService: NotificationsService) {}

  @Get('health')
  health() {
    return { status: 'ok', service: 'notification-service' };
  }

  @Post('notifications')
  send(@Body() body: CreateNotificationDto) {
    return this.notificationsService.send(body);
  }

  @Get('notifications')
  findAll() {
    return this.notificationsService.findAll();
  }

  @Get('notifications/:id')
  findOne(@Param('id') id: string) {
    return this.notificationsService.findOne(id);
  }
}
