import { BadGatewayException, Injectable } from '@nestjs/common';
import { CreateOrderDto } from './orders.dto';

@Injectable()
export class OrdersGatewayService {
  private readonly orderServiceUrl =
    process.env.ORDER_SERVICE_URL ?? 'http://localhost:3001';

  create(input: CreateOrderDto) {
    return this.request('/orders', {
      method: 'POST',
      body: JSON.stringify(input)
    });
  }

  findAll() {
    return this.request('/orders');
  }

  findOne(id: string) {
    return this.request(`/orders/${id}`);
  }

  private async request(path: string, init?: RequestInit) {
    const response = await fetch(`${this.orderServiceUrl}${path}`, {
      ...init,
      headers: {
        'content-type': 'application/json',
        ...init?.headers
      }
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new BadGatewayException({
        message: 'Order service request failed',
        statusCode: response.status,
        details: payload
      });
    }

    return payload;
  }
}
