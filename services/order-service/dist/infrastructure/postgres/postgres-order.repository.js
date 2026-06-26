"use strict";
var __decorate = (this && this.__decorate) || function (decorators, target, key, desc) {
    var c = arguments.length, r = c < 3 ? target : desc === null ? desc = Object.getOwnPropertyDescriptor(target, key) : desc, d;
    if (typeof Reflect === "object" && typeof Reflect.decorate === "function") r = Reflect.decorate(decorators, target, key, desc);
    else for (var i = decorators.length - 1; i >= 0; i--) if (d = decorators[i]) r = (c < 3 ? d(r) : c > 3 ? d(target, key, r) : d(target, key)) || r;
    return c > 3 && r && Object.defineProperty(target, key, r), r;
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.PostgresOrderRepository = void 0;
const common_1 = require("@nestjs/common");
const pg_1 = require("pg");
const order_entity_1 = require("../../domain/entities/order.entity");
let PostgresOrderRepository = class PostgresOrderRepository {
    constructor() {
        this.pool = new pg_1.Pool({
            connectionString: process.env.DATABASE_URL ??
                'postgresql://order_user:order_password@localhost:5434/order_db'
        });
    }
    async onModuleInit() {
        await this.pool.query(`
      CREATE TABLE IF NOT EXISTS orders (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        status TEXT NOT NULL,
        items JSONB NOT NULL,
        total_amount NUMERIC(12, 2) NOT NULL,
        currency TEXT NOT NULL,
        payment JSONB,
        created_at TIMESTAMPTZ NOT NULL
      )
    `);
    }
    async onModuleDestroy() {
        await this.pool.end();
    }
    async save(order) {
        await this.pool.query(`
        INSERT INTO orders (
          id,
          user_id,
          status,
          items,
          total_amount,
          currency,
          payment,
          created_at
        )
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        ON CONFLICT (id)
        DO UPDATE SET
          status = EXCLUDED.status,
          items = EXCLUDED.items,
          total_amount = EXCLUDED.total_amount,
          currency = EXCLUDED.currency,
          payment = EXCLUDED.payment
      `, [
            order.id,
            order.userId,
            order.status,
            JSON.stringify(order.items),
            order.totalAmount,
            order.currency,
            order.payment ? JSON.stringify(order.payment) : null,
            order.createdAt
        ]);
    }
    async findAll() {
        const result = await this.pool.query('SELECT * FROM orders ORDER BY created_at DESC');
        return result.rows.map((row) => this.toDomain(row));
    }
    async findById(id) {
        const result = await this.pool.query('SELECT * FROM orders WHERE id = $1', [id]);
        const row = result.rows[0];
        return row ? this.toDomain(row) : null;
    }
    toDomain(row) {
        return order_entity_1.Order.restore({
            id: row.id,
            userId: row.user_id,
            status: row.status,
            items: row.items,
            totalAmount: Number(row.total_amount),
            currency: row.currency,
            payment: row.payment ?? undefined,
            createdAt: row.created_at.toISOString()
        });
    }
};
exports.PostgresOrderRepository = PostgresOrderRepository;
exports.PostgresOrderRepository = PostgresOrderRepository = __decorate([
    (0, common_1.Injectable)()
], PostgresOrderRepository);
//# sourceMappingURL=postgres-order.repository.js.map