export type OrderStatus = 'PENDING' | 'PAID' | 'PAYMENT_FAILED';
export type PaymentStatus = 'SUCCEEDED' | 'FAILED';
export interface OrderItem {
    productId: string;
    quantity: number;
}
export interface PaymentDetails {
    paymentId: string;
    orderId: string;
    status: PaymentStatus;
    amount: number;
    currency: string;
    processedAt: string;
}
interface CreatePendingOrderInput {
    userId: string;
    items: OrderItem[];
    totalAmount: number;
}
interface RestoreOrderInput {
    id: string;
    userId: string;
    status: OrderStatus;
    items: OrderItem[];
    totalAmount: number;
    currency: string;
    payment?: PaymentDetails;
    createdAt: string;
}
export declare class Order {
    readonly id: string;
    readonly userId: string;
    status: OrderStatus;
    readonly items: OrderItem[];
    readonly totalAmount: number;
    readonly currency: string;
    payment: PaymentDetails | undefined;
    readonly createdAt: string;
    private constructor();
    static createPending(input: CreatePendingOrderInput): Order;
    static restore(input: RestoreOrderInput): Order;
    applyPaymentResult(payment: PaymentDetails): void;
}
export {};
