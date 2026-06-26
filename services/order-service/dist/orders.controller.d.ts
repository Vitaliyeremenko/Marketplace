import { CreateOrderDto } from './orders.dto';
import { OrdersService } from './orders.service';
export declare class OrdersController {
    private readonly ordersService;
    constructor(ordersService: OrdersService);
    health(): {
        status: string;
        service: string;
    };
    create(body: CreateOrderDto): import("./orders.service").Order;
    findAll(): import("./orders.service").Order[];
    findOne(id: string): import("./orders.service").Order;
}
