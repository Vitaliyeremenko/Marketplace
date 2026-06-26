export declare const PAYMENT_CLIENT: unique symbol;
export interface CreatePaymentInput {
    orderId: string;
    userId: string;
    amount: number;
    currency: string;
}
export interface PaymentResult {
    paymentId: string;
    orderId: string;
    status: 'SUCCEEDED' | 'FAILED';
    amount: number;
    currency: string;
    processedAt: string;
}
export interface PaymentClient {
    createPayment(input: CreatePaymentInput): Promise<PaymentResult>;
}
