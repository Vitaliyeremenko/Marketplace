import { CreatePaymentInput, PaymentClient, PaymentResult } from '../../application/ports/payment-client.port';
export declare class HttpPaymentClient implements PaymentClient {
    private readonly logger;
    private readonly paymentServiceUrl;
    createPayment(input: CreatePaymentInput): Promise<PaymentResult>;
}
