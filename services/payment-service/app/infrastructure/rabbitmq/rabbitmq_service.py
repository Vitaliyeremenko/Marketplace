import json
import logging
import os
import asyncio
from typing import Any

import aio_pika
from aio_pika.abc import AbstractChannel, AbstractExchange, AbstractRobustConnection

from app.application.payment_service import PaymentService
from app.infrastructure.postgres.database import async_session_factory
from app.infrastructure.postgres.payment_repository import PostgresPaymentRepository

logger = logging.getLogger("payment-service")

EXCHANGE = "orderplatform.events"
ORDER_CREATED_QUEUE = "payment-service.order-created"
ORDER_CREATED_DLQ = "payment-service.order-created.dlq"
ORDER_CREATED_DEAD_ROUTING_KEY = "order.created.dead"
ORDER_PAYMENT_RESULTS_QUEUE = "order-service.payment-results"
NOTIFICATION_PAYMENT_RESULTS_QUEUE = "notification-service.payment-results"
CONNECT_RETRIES = 30
CONNECT_RETRY_DELAY_SECONDS = 2

connection: AbstractRobustConnection | None = None
channel: AbstractChannel | None = None
outbox_publisher_task: asyncio.Task | None = None
consumer_refresh_task: asyncio.Task | None = None
consumer_tag: str | None = None


async def start_order_created_consumer() -> None:
    global connection
    global channel
    global outbox_publisher_task
    global consumer_refresh_task

    rabbitmq_url = os.getenv(
        "RABBITMQ_URL",
        "amqp://orderplatform:orderplatform@localhost:5672",
    )
    connection = await connect_with_retry(rabbitmq_url)
    await setup_topology()
    outbox_publisher_task = asyncio.create_task(publish_outbox_loop())
    consumer_refresh_task = asyncio.create_task(refresh_consumer_loop())

    logger.warning("Consuming order.created events from queue %s", ORDER_CREATED_QUEUE)


async def setup_topology() -> None:
    global consumer_tag

    active_channel = await get_channel()
    exchange = await active_channel.declare_exchange(
        EXCHANGE,
        aio_pika.ExchangeType.TOPIC,
        durable=True,
    )
    dead_letter_queue = await active_channel.declare_queue(ORDER_CREATED_DLQ, durable=True)
    await dead_letter_queue.bind(
        exchange,
        routing_key=ORDER_CREATED_DEAD_ROUTING_KEY,
    )

    queue = await active_channel.declare_queue(
        ORDER_CREATED_QUEUE,
        durable=True,
        arguments={
            "x-dead-letter-exchange": EXCHANGE,
            "x-dead-letter-routing-key": ORDER_CREATED_DEAD_ROUTING_KEY,
        },
    )
    await queue.bind(exchange, routing_key="order.created")
    await declare_payment_result_queue(
        exchange,
        ORDER_PAYMENT_RESULTS_QUEUE,
    )
    await declare_payment_result_queue(
        exchange,
        NOTIFICATION_PAYMENT_RESULTS_QUEUE,
    )

    if consumer_tag:
        try:
            await queue.cancel(consumer_tag)
        except Exception as error:
            logger.warning("Could not cancel stale consumer %s: %s", consumer_tag, error)

    consumer_tag = await queue.consume(handle_order_created)
    logger.warning(
        "Attached order.created consumer %s with dead letter queue %s",
        consumer_tag,
        ORDER_CREATED_DLQ,
    )


async def get_channel() -> AbstractChannel:
    global connection
    global channel

    rabbitmq_url = os.getenv(
        "RABBITMQ_URL",
        "amqp://orderplatform:orderplatform@localhost:5672",
    )

    if connection is None or getattr(connection, "is_closed", False):
        connection = await connect_with_retry(rabbitmq_url)
        channel = None

    if channel is None or getattr(channel, "is_closed", False):
        channel = await connection.channel()
        await channel.set_qos(prefetch_count=10)

    return channel


async def refresh_consumer_loop() -> None:
    while True:
        try:
            if channel is None or getattr(channel, "is_closed", False) or consumer_tag is None:
                await setup_topology()
        except asyncio.CancelledError:
            raise
        except Exception as error:
            reset_channel()
            logger.warning("Payment consumer refresh failed: %s", error)

        await asyncio.sleep(10)


def reset_channel() -> None:
    global channel
    global consumer_tag

    channel = None
    consumer_tag = None


async def declare_payment_result_queue(
    exchange: AbstractExchange,
    queue_name: str,
) -> None:
    if not channel:
        raise RuntimeError("RabbitMQ channel is not available")

    queue = await channel.declare_queue(queue_name, durable=True)
    await queue.bind(exchange, routing_key="payment.succeeded")
    await queue.bind(exchange, routing_key="payment.failed")


async def connect_with_retry(rabbitmq_url: str) -> AbstractRobustConnection:
    last_error: Exception | None = None

    for attempt in range(1, CONNECT_RETRIES + 1):
        try:
            return await aio_pika.connect_robust(rabbitmq_url)
        except Exception as error:
            last_error = error
            logger.warning(
                "RabbitMQ connection attempt %s/%s failed: %s",
                attempt,
                CONNECT_RETRIES,
                error,
            )
            await asyncio.sleep(CONNECT_RETRY_DELAY_SECONDS)

    raise RuntimeError("RabbitMQ connection failed after retries") from last_error


async def close_rabbitmq() -> None:
    if consumer_refresh_task:
        consumer_refresh_task.cancel()

    if outbox_publisher_task:
        outbox_publisher_task.cancel()

    if connection:
        await connection.close()


async def handle_order_created(message: aio_pika.IncomingMessage) -> None:
    async with message.process(requeue=False):
        payload = json.loads(message.body.decode())
        metadata = payload.get("metadata", {})
        data = payload.get("data", payload)
        event_id = metadata.get("eventId", data["orderId"])
        correlation_id = metadata.get("correlationId", event_id)

        logger.warning("Consumed order.created for order %s", data["orderId"])

        async with async_session_factory() as session:
            repository = PostgresPaymentRepository(session=session)
            payment_service = PaymentService(repository=repository)
            await payment_service.create_payment_for_order_created(
                event_id=event_id,
                correlation_id=correlation_id,
                order_id=data["orderId"],
                user_id=data["userId"],
                amount=data["totalAmount"],
                currency=data["currency"],
            )


async def publish_outbox_loop() -> None:
    while True:
        try:
            await publish_pending_outbox_messages()
        except asyncio.CancelledError:
            raise
        except Exception as error:
            logger.warning("Payment outbox publish loop failed: %s", error)

        await asyncio.sleep(2)


async def publish_pending_outbox_messages() -> None:
    async with async_session_factory() as session:
        repository = PostgresPaymentRepository(session=session)
        messages = await repository.find_pending_outbox_messages()

        for message in messages:
            try:
                await publish_event(message.routing_key, message.payload)
                await repository.mark_outbox_published(message.id)
                logger.warning(
                    "Published payment outbox message %s with routing key %s",
                    message.id,
                    message.routing_key,
                )
            except Exception as error:
                await repository.mark_outbox_failed(message.id, str(error))
                logger.warning(
                    "Failed to publish payment outbox message %s: %s",
                    message.id,
                    error,
                )


async def publish_payment_result(event: dict[str, Any]) -> None:
    data = event.get("data", event)
    routing_key = "payment.succeeded" if data["status"] == "SUCCEEDED" else "payment.failed"
    await publish_event(routing_key, event)
    logger.warning("Published %s for order %s", routing_key, data["orderId"])


async def publish_event(routing_key: str, event: dict[str, Any]) -> None:
    active_channel = await get_channel()
    exchange = await active_channel.get_exchange(EXCHANGE)
    await exchange.publish(
        aio_pika.Message(
            body=json.dumps(event).encode(),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        ),
        routing_key=routing_key,
    )
