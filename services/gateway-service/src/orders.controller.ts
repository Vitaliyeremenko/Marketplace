import { Body, Controller, Get, Param, Post } from '@nestjs/common';
import { CreateOrderDto } from './orders.dto';
import { OrdersGatewayService } from './orders-gateway.service';

@Controller()
export class OrdersController {
  constructor(private readonly ordersGatewayService: OrdersGatewayService) {}

  @Get('health')
  health() {
    return { status: 'ok', service: 'gateway-service' };
  }

  @Post('orders')
  create(@Body() body: CreateOrderDto) {
    return this.ordersGatewayService.create(body);
  }

  @Get('orders')
  findAll() {
    return this.ordersGatewayService.findAll();
  }

  @Get('orders/:id')
  findOne(@Param('id') id: string) {
    return this.ordersGatewayService.findOne(id);
  }
}
