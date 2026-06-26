import { BadGatewayException, Injectable } from '@nestjs/common';

@Injectable()
export class CatalogGatewayService {
  private readonly catalogServiceUrl =
    process.env.CATALOG_SERVICE_URL ?? 'http://localhost:8000';

  findAll() {
    return this.request('/products');
  }

  findOne(id: string) {
    return this.request(`/products/${id}`);
  }

  private async request(path: string) {
    const response = await fetch(`${this.catalogServiceUrl}${path}`, {
      headers: {
        'content-type': 'application/json'
      }
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new BadGatewayException({
        message: 'Catalog service request failed',
        statusCode: response.status,
        details: payload
      });
    }

    return payload;
  }
}
