import { CreateOrderDto } from './orders.dto';
export interface Order {
    id: string;
    userId: string;
    status: 'PENDING';
    items: Array<{
        productId: string;
        quantity: number;
    }>;
    createdAt: string;
}
export declare class OrdersService {
    private readonly orders;
    create(input: CreateOrderDto): Order;
    findAll(): Order[];
    findOne(id: string): Order;
}
