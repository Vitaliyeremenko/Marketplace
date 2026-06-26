import { CreateOrderDto } from '../api/dto/create-order.dto';
import { Order } from '../domain/entities/order.entity';
import { OrderRepository } from '../domain/repositories/order.repository';
import { PaymentClient } from './ports/payment-client.port';
export declare class OrdersService {
    private readonly orderRepository;
    private readonly paymentClient;
    private readonly logger;
    constructor(orderRepository: OrderRepository, paymentClient: PaymentClient);
    create(input: CreateOrderDto): Promise<Order>;
    findAll(): Promise<Order[]>;
    findOne(id: string): Promise<Order>;
    private calculateTotalAmount;
}
