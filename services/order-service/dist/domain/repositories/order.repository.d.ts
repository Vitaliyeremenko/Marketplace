import { Order } from '../entities/order.entity';
export declare const ORDER_REPOSITORY: unique symbol;
export interface OrderRepository {
    save(order: Order): Promise<void>;
    findAll(): Promise<Order[]>;
    findById(id: string): Promise<Order | null>;
}
