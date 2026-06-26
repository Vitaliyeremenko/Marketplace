"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.OrdersGatewayService = void 0;
const common_1 = require("@nestjs/common");
let OrdersGatewayService = class OrdersGatewayService {
    constructor() {
        this.orderServiceUrl = process.env.ORDER_SERVICE_URL ?? 'http://localhost:3001';
    }
    create(input) {
        return this.request('/orders', {
            method: 'POST',
            body: JSON.stringify(input)
        });
    }
    findAll() {
        return this.request('/orders');
    }
    findOne(id) {
        return this.request(`/orders/${id}`);
    }
    async request(path, init) {
        const response = await fetch(`${this.orderServiceUrl}${path}`, {
            ...init,
            headers: {
                'content-type': 'application/json',
                ...init?.headers
            }
        });
        const payload = await response.json();
        if (!response.ok) {
            throw new common_1.BadGatewayException({
                message: 'Order service request failed',
                statusCode: response.status,
                details: payload
            });
        }
        return payload;
    }
};
exports.OrdersGatewayService = OrdersGatewayService;
exports.OrdersGatewayService = OrdersGatewayService = __decorate([
    (0, common_1.Injectable)()
], OrdersGatewayService);
//# sourceMappingURL=orders-gateway.service.js.map