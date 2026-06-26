import { OnModuleDestroy, OnModuleInit } from '@nestjs/common';
import { Order } from '../../domain/entities/order.entity';
import { OrderRepository } from '../../domain/repositories/order.repository';
export declare class PostgresOrderRepository implements OrderRepository, OnModuleInit, OnModuleDestroy {
    private readonly pool;
    onModuleInit(): Promise<void>;
    onModuleDestroy(): Promise<void>;
    save(order: Order): Promise<void>;
    findAll(): Promise<Order[]>;
    findById(id: string): Promise<Order | null>;
    private toDomain;
}
