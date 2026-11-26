"""Camunda 8 Python job worker for Functionality 1 (Order and Checkout).

Handles all automated service and send tasks in:
  camunda/order-checkout/functionality-1-order-and-checkout.bpmn

Defaults to local Camunda 8 Run (localhost:26500, no API keys required).
Set LOCAL_MODE=false in .env to connect to Camunda 8 SaaS instead.
"""

import asyncio
import logging
import os
import uuid
from typing import Any

from dotenv import load_dotenv
from pyzeebe import (
    Job,
    ZeebeWorker,
    create_camunda_cloud_channel,
    create_insecure_channel,
)

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("f1-worker")

# Simulated product catalogue & inventory (Bristol Regional Food Network)
CATALOG: dict[str, dict[str, Any]] = {
    "apple-box": {
        "name": "Organic Apple Box",
        "producerId": "hillside-farm",
        "producerName": "Hillside Farm",
        "unitPrice": 2.50,
        "stock": 20,
        "delivery": "Hillside Farm: home delivery Thursday",
    },
    "bread-loaf": {
        "name": "Sourdough Bread Loaf",
        "producerId": "bristol-bakery",
        "producerName": "Bristol Bakery",
        "unitPrice": 3.00,
        "stock": 10,
        "delivery": "Bristol Bakery: collection Friday",
    },
}

RESERVATIONS: dict[str, list[dict[str, Any]]] = {}
ORDERS: dict[str, dict[str, Any]] = {}


def normalise_basket(
    basket_items: list[dict[str, Any]] | None,
    product_id: str | None,
    requested_quantity: int | float | None,
) -> list[dict[str, Any]]:
    """Return a consistent list of basket line items."""
    if basket_items and isinstance(basket_items, list):
        return basket_items
    if product_id == "remaining-basket-items" or not product_id:
        return [{"productId": "bread-loaf", "requestedQuantity": 2}]
    qty = int(requested_quantity) if requested_quantity is not None else 1
    return [{"productId": product_id, "requestedQuantity": max(qty, 1)}]


def build_channel():
    local_mode = os.environ.get("LOCAL_MODE", "true").lower() != "false"
    if local_mode:
        address = os.environ.get("ZEEBE_ADDRESS", "localhost:26500")
        logger.info("Connecting to local Camunda 8 Run at %s", address)
        return create_insecure_channel(grpc_address=address)

    logger.info("Connecting to Camunda 8 SaaS cluster %s", os.environ["ZEEBE_CLUSTER_ID"])
    return create_camunda_cloud_channel(
        client_id=os.environ["ZEEBE_CLIENT_ID"],
        client_secret=os.environ["ZEEBE_CLIENT_SECRET"],
        cluster_id=os.environ["ZEEBE_CLUSTER_ID"],
        region=os.environ.get("ZEEBE_REGION", "bru-2"),
    )


async def main() -> None:
    channel = build_channel()
    worker = ZeebeWorker(channel)

    @worker.task(task_type="identify-producers")
    async def identify_producers(
        basketItems: list[dict[str, Any]] | None = None,
        productId: str = "apple-box",
        requestedQuantity: int = 5,
    ) -> dict[str, Any]:
        items = normalise_basket(basketItems, productId, requestedQuantity)
        producers: list[str] = []
        summary_parts: list[str] = []
        total = 0.0

        for item in items:
            pid = item["productId"]
            qty = int(item.get("requestedQuantity", 1))
            product = CATALOG.get(pid)
            if not product:
                continue
            if product["producerId"] not in producers:
                producers.append(product["producerId"])
            line_total = round(product["unitPrice"] * qty, 2)
            total = round(total + line_total, 2)
            summary_parts.append(
                f"{product['producerName']}: {pid} x{qty} ({line_total:.2f} GBP)"
            )

        logger.info("Identified producers %s (total %.2f GBP)", producers, total)
        return {
            "basketItems": items,
            "orderProducers": producers,
            "producerSummary": "; ".join(summary_parts),
            "estimatedTotal": total,
        }

    @worker.task(task_type="determine-delivery-arrangements")
    async def determine_delivery_arrangements(
        orderProducers: list[str] | None = None,
    ) -> dict[str, Any]:
        producers = orderProducers or ["hillside-farm"]
        arrangements: list[str] = []
        for product in CATALOG.values():
            if (
                product["producerId"] in producers
                and product["delivery"] not in arrangements
            ):
                arrangements.append(product["delivery"])
        summary = "; ".join(arrangements) or "Standard local collection"
        logger.info("Delivery arrangements: %s", summary)
        return {"deliveryArrangementsSummary": summary}

    @worker.task(task_type="reserve-stock")
    async def reserve_stock(
        job: Job,
        basketId: str = "BASKET-1001",
        basketItems: list[dict[str, Any]] | None = None,
        productId: str = "apple-box",
        requestedQuantity: int = 5,
        simulateReservationFailure: bool = False,
    ) -> dict[str, Any]:
        items = normalise_basket(basketItems, productId, requestedQuantity)

        if simulateReservationFailure:
            logger.warning("Simulating stock reservation failure for %s", basketId)
            await job.set_error_status(
                message="Simulated stock reservation failure",
                error_code="ERR_STOCK_RESERVE",
            )
            return {}

        for item in items:
            product = CATALOG.get(item["productId"])
            qty = int(item.get("requestedQuantity", 1))
            if not product or product["stock"] < qty:
                logger.warning("Insufficient stock to reserve %s", item)
                await job.set_error_status(
                    message=f"Insufficient stock for {item['productId']}",
                    error_code="ERR_STOCK_RESERVE",
                )
                return {}

        for item in items:
            CATALOG[item["productId"]]["stock"] -= int(item.get("requestedQuantity", 1))
        RESERVATIONS[basketId] = items
        logger.info("Reserved stock for %s: %s", basketId, items)
        return {"stockReserved": True}

    @worker.task(task_type="create-marketplace-order")
    async def create_marketplace_order(
        job: Job,
        basketId: str = "BASKET-1001",
        customerId: str = "CUST-001",
        basketItems: list[dict[str, Any]] | None = None,
        productId: str = "apple-box",
        requestedQuantity: int = 5,
        simulateOrderFailure: bool = False,
    ) -> dict[str, Any]:
        if simulateOrderFailure:
            logger.warning("Simulating order creation failure for %s", basketId)
            await job.set_error_status(
                message="Simulated order creation failure",
                error_code="ERR_ORDER_CREATE",
            )
            return {}

        items = normalise_basket(basketItems, productId, requestedQuantity)
        payment_amount = round(
            sum(
                CATALOG[i["productId"]]["unitPrice"] * int(i.get("requestedQuantity", 1))
                for i in items
                if i["productId"] in CATALOG
            ),
            2,
        )
        if payment_amount <= 0:
            payment_amount = 18.50

        order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
        ORDERS[order_id] = {
            "orderId": order_id,
            "basketId": basketId,
            "customerId": customerId,
            "items": items,
            "paymentAmount": payment_amount,
        }
        logger.info("Created order %s for %.2f GBP", order_id, payment_amount)
        return {"orderId": order_id, "paymentAmount": payment_amount}

    @worker.task(task_type="record-order-creation-failure")
    async def record_order_creation_failure(
        basketId: str = "BASKET-1001",
        retryCount: int = 0,
    ) -> dict[str, Any]:
        logger.warning(
            "Recorded order creation failure for %s (attempt %d)",
            basketId,
            retryCount + 1,
        )
        return {"lastFailureRecorded": True}

    @worker.task(task_type="notify-customer-order-failure")
    async def notify_customer_order_failure(
        customerId: str = "CUST-001",
        basketId: str = "BASKET-1001",
    ) -> dict[str, Any]:
        logger.info(
            "Notified customer %s that order creation failed for basket %s",
            customerId,
            basketId,
        )
        return {"customerNotifiedOfFailure": True}

    @worker.task(task_type="release-stock-reservation")
    async def release_stock_reservation(
        basketId: str = "BASKET-1001",
    ) -> dict[str, Any]:
        reserved = RESERVATIONS.pop(basketId, [])
        for item in reserved:
            if item["productId"] in CATALOG:
                CATALOG[item["productId"]]["stock"] += int(
                    item.get("requestedQuantity", 1)
                )
        logger.info("Released stock reservation for %s", basketId)
        return {"stockReserved": False}

    @worker.task(task_type="split-producer-order-elements")
    async def split_producer_order_elements(
        orderId: str = "ORD-1001",
        producer: str = "hillside-farm",
    ) -> dict[str, Any]:
        logger.info("Created producer sub-order for %s on %s", producer, orderId)
        return {
            "producerSubOrder": {
                "producerId": producer,
                "orderId": orderId,
                "status": "CREATED",
            }
        }

    logger.info("Functionality 1 worker started. Listening for Zeebe jobs...")
    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())
