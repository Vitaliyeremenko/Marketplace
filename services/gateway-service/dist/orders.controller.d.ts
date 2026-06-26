import { CreateOrderDto } from './orders.dto';
import { OrdersGatewayService } from './orders-gateway.service';
export declare class OrdersController {
    private readonly ordersGatewayService;
    constructor(ordersGatewayService: OrdersGatewayService);
    health(): {
        status: string;
        service: string;
    };
    create(body: CreateOrderDto): Promise<any>;
    findAll(): Promise<any>;
    findOne(id: string): Promise<any>;
}
