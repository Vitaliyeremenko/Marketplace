"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var HttpPaymentClient_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.HttpPaymentClient = void 0;
const common_1 = require("@nestjs/common");
let HttpPaymentClient = HttpPaymentClient_1 = class HttpPaymentClient {
    constructor() {
        this.logger = new common_1.Logger(HttpPaymentClient_1.name);
        this.paymentServiceUrl = process.env.PAYMENT_SERVICE_URL ?? 'http://localhost:8000';
    }
    async createPayment(input) {
        this.logger.log(`Calling Payment service for order ${input.orderId} at ${this.paymentServiceUrl}/payments`);
        const response = await fetch(`${this.paymentServiceUrl}/payments`, {
            method: 'POST',
            headers: {
                'content-type': 'application/json'
            },
            body: JSON.stringify(input)
        });
        const payload = await response.json();
        this.logger.log(`Payment service responded with HTTP ${response.status} for order ${input.orderId}`);
        if (!response.ok) {
            throw new common_1.BadGatewayException({
                message: 'Payment service request failed',
                statusCode: response.status,
                details: payload
            });
        }
        return payload;
    }
};
exports.HttpPaymentClient = HttpPaymentClient;
exports.HttpPaymentClient = HttpPaymentClient = HttpPaymentClient_1 = __decorate([
    (0, common_1.Injectable)()
], HttpPaymentClient);
//# sourceMappingURL=http-payment-client.js.map