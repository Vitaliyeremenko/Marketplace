import { Module } from '@nestjs/common';
import { CatalogController } from './catalog.controller';
import { CatalogGatewayService } from './catalog-gateway.service';
import { OrdersController } from './orders.controller';
import { OrdersGatewayService } from './orders-gateway.service';

@Module({
  controllers: [OrdersController, CatalogController],
  providers: [OrdersGatewayService, CatalogGatewayService]
})
export class AppModule {}
