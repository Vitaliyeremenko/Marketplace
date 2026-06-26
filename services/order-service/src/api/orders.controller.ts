import { Body, Controller, Get, Param, Post } from '@nestjs/common';
import { OrdersService } from '../application/orders.service';
import { CreateOrderDto } from './dto/create-order.dto';

@Controller()
export class OrdersController {
  constructor(private readonly ordersService: OrdersService) {}

  @Get('health')
  health() {
    return { status: 'ok', service: 'order-service' };
  }

  @Post('orders')
  create(@Body() body: CreateOrderDto) {
    return this.ordersService.create(body);
  }

  @Get('orders')
  findAll() {
    return this.ordersService.findAll();
  }

  @Get('orders/:id')
  findOne(@Param('id') id: string) {
    return this.ordersService.findOne(id);
  }
}
