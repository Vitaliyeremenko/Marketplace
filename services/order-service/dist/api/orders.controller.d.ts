import { OrdersService } from '../application/orders.service';
import { CreateOrderDto } from './dto/create-order.dto';
export declare class OrdersController {
    private readonly ordersService;
    constructor(ordersService: OrdersService);
    health(): {
        status: string;
        service: string;
    };
    create(body: CreateOrderDto): Promise<import("../domain/entities/order.entity").Order>;
    findAll(): Promise<import("../domain/entities/order.entity").Order[]>;
    findOne(id: string): Promise<import("../domain/entities/order.entity").Order>;
}
