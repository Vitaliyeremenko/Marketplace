"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.AppModule = void 0;
const common_1 = require("@nestjs/common");
const orders_controller_1 = require("./api/orders.controller");
const orders_service_1 = require("./application/orders.service");
const payment_client_port_1 = require("./application/ports/payment-client.port");
const order_repository_1 = require("./domain/repositories/order.repository");
const http_payment_client_1 = require("./infrastructure/payment/http-payment-client");
const postgres_order_repository_1 = require("./infrastructure/postgres/postgres-order.repository");
let AppModule = class AppModule {
};
exports.AppModule = AppModule;
exports.AppModule = AppModule = __decorate([
    (0, common_1.Module)({
        controllers: [orders_controller_1.OrdersController],
        providers: [
            orders_service_1.OrdersService,
            http_payment_client_1.HttpPaymentClient,
            postgres_order_repository_1.PostgresOrderRepository,
            {
                provide: payment_client_port_1.PAYMENT_CLIENT,
                useExisting: http_payment_client_1.HttpPaymentClient
            },
            {
                provide: order_repository_1.ORDER_REPOSITORY,
                useExisting: postgres_order_repository_1.PostgresOrderRepository
            }
        ]
    })
], AppModule);
//# sourceMappingURL=app.module.js.map