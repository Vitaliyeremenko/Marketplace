"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Order = void 0;
const crypto_1 = require("crypto");
class Order {
    constructor(id, userId, status, items, totalAmount, currency, payment, createdAt) {
        this.id = id;
        this.userId = userId;
        this.status = status;
        this.items = items;
        this.totalAmount = totalAmount;
        this.currency = currency;
        this.payment = payment;
        this.createdAt = createdAt;
    }
    static createPending(input) {
        return new Order((0, crypto_1.randomUUID)(), input.userId, 'PENDING', input.items, input.totalAmount, 'USD', undefined, new Date().toISOString());
    }
    static restore(input) {
        return new Order(input.id, input.userId, input.status, input.items, input.totalAmount, input.currency, input.payment, input.createdAt);
    }
    applyPaymentResult(payment) {
        this.payment = payment;
        this.status = payment.status === 'SUCCEEDED' ? 'PAID' : 'PAYMENT_FAILED';
    }
}
exports.Order = Order;
//# sourceMappingURL=order.entity.js.map