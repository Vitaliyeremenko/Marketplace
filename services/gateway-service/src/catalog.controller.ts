import { Controller, Get, Param } from '@nestjs/common';
import { CatalogGatewayService } from './catalog-gateway.service';

@Controller('catalog')
export class CatalogController {
  constructor(private readonly catalogGatewayService: CatalogGatewayService) {}

  @Get('products')
  findAll() {
    return this.catalogGatewayService.findAll();
  }

  @Get('products/:id')
  findOne(@Param('id') id: string) {
    return this.catalogGatewayService.findOne(id);
  }
}
