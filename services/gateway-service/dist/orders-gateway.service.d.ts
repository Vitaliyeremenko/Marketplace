import { CreateOrderDto } from './orders.dto';
export declare class OrdersGatewayService {
    private readonly orderServiceUrl;
    create(input: CreateOrderDto): Promise<any>;
    findAll(): Promise<any>;
    findOne(id: string): Promise<any>;
    private request;
}
