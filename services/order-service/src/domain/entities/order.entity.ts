import { randomUUID } from 'crypto';

export type OrderStatus = 'PENDING' | 'PAID' | 'PAYMENT_FAILED';
export type PaymentStatus = 'SUCCEEDED' | 'FAILED';

export interface OrderItem {
  productId: string;
  quantity: number;
}

export interface PaymentDetails {
  paymentId: string;
  orderId: string;
  userId?: string;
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

export class Order {
  private constructor(
    public readonly id: string,
    public readonly userId: string,
    public status: OrderStatus,
    public readonly items: OrderItem[],
    public readonly totalAmount: number,
    public readonly currency: string,
    public payment: PaymentDetails | undefined,
    public readonly createdAt: string
  ) {}

  static createPending(input: CreatePendingOrderInput): Order {
    return new Order(
      randomUUID(),
      input.userId,
      'PENDING',
      input.items,
      input.totalAmount,
      'USD',
      undefined,
      new Date().toISOString()
    );
  }

  static restore(input: RestoreOrderInput): Order {
    return new Order(
      input.id,
      input.userId,
      input.status,
      input.items,
      input.totalAmount,
      input.currency,
      input.payment,
      input.createdAt
    );
  }

  applyPaymentResult(payment: PaymentDetails): void {
    this.payment = payment;
    this.status = payment.status === 'SUCCEEDED' ? 'PAID' : 'PAYMENT_FAILED';
  }
}
