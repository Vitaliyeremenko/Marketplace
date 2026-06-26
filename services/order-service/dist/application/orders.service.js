"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
var __metadata = (this && this.__metadata) || function (k, v) {
    if (typeof Reflect === "object" && typeof Reflect.metadata === "function") return Reflect.metadata(k, v);
};
var __param = (this && this.__param) || function (paramIndex, decorator) {
    return function (target, key) { decorator(target, key, paramIndex); }
};
var OrdersService_1;
Object.defineProperty(exports, "__esModule", { value: true });
exports.OrdersService = void 0;
const common_1 = require("@nestjs/common");
const order_entity_1 = require("../domain/entities/order.entity");
const order_repository_1 = require("../domain/repositories/order.repository");
const payment_client_port_1 = require("./ports/payment-client.port");
let OrdersService = OrdersService_1 = class OrdersService {
    constructor(orderRepository, paymentClient) {
        this.orderRepository = orderRepository;
        this.paymentClient = paymentClient;
        this.logger = new common_1.Logger(OrdersService_1.name);
    }
    async create(input) {
        const order = order_entity_1.Order.createPending({
            userId: input.userId,
            items: input.items,
            totalAmount: this.calculateTotalAmount(input)
        });
        await this.orderRepository.save(order);
        this.logger.log(`Created order ${order.id} with status ${order.status}; requesting payment`);
        const payment = await this.paymentClient.createPayment({
            orderId: order.id,
            userId: order.userId,
            amount: order.totalAmount,
            currency: order.currency
        });
        order.applyPaymentResult(payment);
        await this.orderRepository.save(order);
        this.logger.log(`Payment ${payment.paymentId} returned ${payment.status}; order ${order.id} is now ${order.status}`);
        return order;
    }
    async findAll() {
        return this.orderRepository.findAll();
    }
    async findOne(id) {
        const order = await this.orderRepository.findById(id);
        if (!order) {
            throw new common_1.NotFoundException(`Order ${id} was not found`);
        }
        return order;
    }
    calculateTotalAmount(input) {
        return input.items.reduce((sum, item) => sum + item.quantity * 10, 0);
    }
};
exports.OrdersService = OrdersService;
exports.OrdersService = OrdersService = OrdersService_1 = __decorate([
    (0, common_1.Injectable)(),
    __param(0, (0, common_1.Inject)(order_repository_1.ORDER_REPOSITORY)),
    __param(1, (0, common_1.Inject)(payment_client_port_1.PAYMENT_CLIENT)),
    __metadata("design:paramtypes", [Object, Object])
], OrdersService);
//# sourceMappingURL=orders.service.js.map