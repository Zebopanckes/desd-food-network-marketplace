#Starting f2_worker = .\.venv\Scripts\python.exe f2_worker.py
# .\.venv\Scripts\python.exe start_payment.py 



import asyncio
import logging
import os
import uuid

from dotenv import load_dotenv
from pyzeebe import (
    JobController,
    default_exception_handler,
    ZeebeWorker,
    ZeebeClient,
    create_insecure_channel
)

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("f2-worker")

# Simulated storage
ORDERS = {}
PENDING_SETTLEMENTS = {}
SETTLEMENT_BATCHES = {}


# NOTIFICATION ERROR HANDLING

class NotificationError(Exception):
    pass


async def handle_notification_error(exception, job, job_controller):
    if isinstance(exception, NotificationError):
        await job_controller.set_error_status(
            message=str(exception),
            error_code="ERR_PRODUCER_NOTIFY"
        )
    else:
        await default_exception_handler(
            exception, job, job_controller
        )


async def main():
    address = os.environ.get("ZEEBE_ADDRESS", "localhost:26500")
    logger.info("Connecting to local Camunda 8 Run at %s", address)
    channel = create_insecure_channel(
        grpc_address=address
    )

    worker = ZeebeWorker(channel)
    client = ZeebeClient(channel)

    # PAYMENT PROCESSING

    @worker.task(task_type="send-payment-request")
    async def send_payment_request(
        orderId: str,
        paymentAmount: float,
        paymentRequestId: str,
        paymentRetryCount: int = 0,
        paymentScenario: str = "success"
    ):
        logger.info(
            "Payment requested for %s: £%.2f",
            orderId,
            paymentAmount
        )

        if paymentScenario == "unavailable":
            logger.warning("Payment service unavailable")
            return {"paymentRequestId": paymentRequestId}

        successful = not (
            paymentScenario == "decline"
            or (
                paymentScenario == "decline-once"
                and paymentRetryCount == 0
            )
        )

        await client.publish_message(
            name="Payment result",
            correlation_key=paymentRequestId,
            variables={
                "paymentSuccessful": successful,
                "paymentReference": (
                    f"TXN-{paymentRequestId}"
                    if successful else None
                ),
                "paymentFailureReason": (
                    None if successful
                    else "Payment declined"
                )
            },
            time_to_live_in_milliseconds=60000
        )

        logger.info(
            "Payment result for %s: %s",
            orderId,
            successful
        )

        return {"paymentRequestId": paymentRequestId}

    @worker.task(task_type="confirm-order")
    async def confirm_order(orderId: str):
        ORDERS[orderId] = "CONFIRMED"

        logger.info("Order %s confirmed", orderId)

        return {"orderStatus": "CONFIRMED"}

    @worker.task(task_type="update-inventory")
    async def update_inventory(orderId: str):
        logger.info(
            "Inventory update simulated for %s",
            orderId
        )

        return {"inventoryUpdated": True}

    @worker.task(task_type="send-order-confirmation")
    async def send_order_confirmation(
        orderId: str,
        customerId: str
    ):
        logger.info(
            "Order confirmation sent to %s for %s",
            customerId,
            orderId
        )

        return {"customerNotified": True}

    # PRODUCER NOTIFICATIONS

    @worker.task(
        task_type="notify-producers",
        exception_handler=handle_notification_error
    )
    async def notify_producers(
        orderId: str,
        orderProducers: list,
        notificationScenario: str = "success"
    ):
        if notificationScenario in ("fail-once", "fail"):
            raise NotificationError(
                "Producer notification failed"
            )

        for producer in orderProducers:
            logger.info(
                "Producer %s notified about %s",
                producer,
                orderId
            )

        return {"producerNotificationStatus": "SENT"}

    @worker.task(task_type="record-notification-failure")
    async def record_notification_failure(orderId: str):
        logger.warning(
            "Notification failure recorded for %s",
            orderId
        )

        return {"notificationFailureRecorded": True}

    @worker.task(
        task_type="retry-producer-notification",
        exception_handler=handle_notification_error
    )
    async def retry_producer_notification(
        orderId: str,
        orderProducers: list,
        notificationScenario: str = "success"
    ):
        if notificationScenario == "fail":
            raise NotificationError(
                "Producer notification retry failed"
            )

        for producer in orderProducers:
            logger.info(
                "Notification retried for %s: %s",
                producer,
                orderId
            )

        return {
            "producerNotificationStatus": "SENT_ON_RETRY"
        }

    @worker.task(
        task_type="flag-producer-notification-followup"
    )
    async def flag_producer_notification_followup(
        orderId: str
    ):
        logger.warning(
            "Manual notification follow-up for %s",
            orderId
        )

        return {
            "producerNotificationStatus":
                "MANUAL_FOLLOWUP_REQUIRED"
        }

    # PAYMENT EXCEPTIONS

    @worker.task(
        task_type="notify-customer-payment-decline"
    )
    async def notify_customer_payment_decline(
        customerId: str,
        orderId: str
    ):
        logger.warning(
            "Customer %s notified of declined payment for %s",
            customerId,
            orderId
        )

        return {}

    @worker.task(
        task_type="record-payment-service-unavailable"
    )
    async def record_payment_service_unavailable(
        orderId: str
    ):
        logger.warning(
            "Payment service unavailable for %s",
            orderId
        )

        return {}

    @worker.task(
        task_type="notify-customer-payment-issue"
    )
    async def notify_customer_payment_issue(
        customerId: str,
        orderId: str
    ):
        logger.info(
            "Customer %s notified of payment issue for %s",
            customerId,
            orderId
        )

        return {"paymentIssueNotified": True}

    @worker.task(task_type="cancel-order")
    async def cancel_order(orderId: str):
        ORDERS[orderId] = "CANCELLED"

        logger.info("Order %s cancelled", orderId)

        return {"orderStatus": "CANCELLED"}

    # PENDING SETTLEMENTS

    @worker.task(task_type="record-pending-settlements")
    async def record_pending_settlements(
        orderId: str,
        producerAllocations: list
    ):
        if orderId not in PENDING_SETTLEMENTS:
            PENDING_SETTLEMENTS[orderId] = {
                "allocations": producerAllocations,
                "status": "PENDING"
            }

        logger.info(
            "Pending settlements recorded for %s: %s",
            orderId,
            producerAllocations
        )

        return {"pendingSettlementRecorded": True}

    # WEEKLY SETTLEMENTS

    @worker.task(task_type="retrieve-pending-settlements")
    async def retrieve_pending_settlements():
        pending = [
            order_id
            for order_id, settlement
            in PENDING_SETTLEMENTS.items()
            if settlement["status"] == "PENDING"
        ]

        batch_id = f"BATCH-{uuid.uuid4().hex[:8]}"

        if pending:
            SETTLEMENT_BATCHES[batch_id] = {
                "orders": pending,
                "status": "PROCESSING"
            }

            for order_id in pending:
                PENDING_SETTLEMENTS[order_id]["status"] = (
                    "PROCESSING"
                )

        logger.info(
            "Retrieved %d pending settlements",
            len(pending)
        )

        return {
            "pendingSettlementsFound": bool(pending),
            "settlementBatchId": batch_id
        }

    async def publish_settlement_result(
        request_id,
        batch_id,
        retry_count
    ):
        if batch_id not in SETTLEMENT_BATCHES:
            raise ValueError("Unknown settlement batch")

        scenario = os.getenv(
            "SETTLEMENT_SCENARIO",
            "success"
        )

        if scenario == "unavailable":
            logger.warning("Settlement service unavailable")
            return

        successful = not (
            scenario == "fail"
            or (
                scenario == "fail-once"
                and retry_count == 0
            )
        )

        await client.publish_message(
            name="Settlement result",
            correlation_key=request_id,
            variables={
                "settlementSuccessful": successful,
                "settlementFailureReason": (
                    None if successful
                    else "Settlement failed"
                )
            },
            time_to_live_in_milliseconds=60000
        )

    @worker.task(task_type="initiate-weekly-settlements")
    async def initiate_weekly_settlements(
        settlementBatchId: str,
        settlementRequestId: str,
        settlementRetryCount: int = 0
    ):
        logger.info(
            "Initiating settlement batch %s",
            settlementBatchId
        )

        await publish_settlement_result(
            settlementRequestId,
            settlementBatchId,
            settlementRetryCount
        )

        return {}

    @worker.task(task_type="record-successful-settlement")
    async def record_successful_settlement(
        settlementBatchId: str
    ):
        batch = SETTLEMENT_BATCHES[settlementBatchId]

        for order_id in batch["orders"]:
            PENDING_SETTLEMENTS[order_id]["status"] = (
                "COMPLETED"
            )

        batch["status"] = "COMPLETED"

        logger.info(
            "Settlement %s completed",
            settlementBatchId
        )

        return {"settlementStatus": "COMPLETED"}

    @worker.task(task_type="notify-producers-settlement")
    async def notify_producers_settlement(
        settlementBatchId: str
    ):
        batch = SETTLEMENT_BATCHES[settlementBatchId]

        for order_id in batch["orders"]:
            allocations = (
                PENDING_SETTLEMENTS[order_id]["allocations"]
            )

            for allocation in allocations:
                logger.info(
                    "Producer settlement notification: %s",
                    allocation
                )

        return {"settlementNotificationSent": True}

    @worker.task(task_type="record-settlement-failure")
    async def record_settlement_failure(
        settlementBatchId: str
    ):
        SETTLEMENT_BATCHES[settlementBatchId]["status"] = (
            "FAILED"
        )

        logger.warning(
            "Settlement failure recorded for %s",
            settlementBatchId
        )

        return {}

    @worker.task(task_type="retry-failed-settlements")
    async def retry_failed_settlements(
        settlementBatchId: str,
        settlementRequestId: str,
        settlementRetryCount: int
    ):
        logger.info(
            "Retrying settlement %s",
            settlementBatchId
        )

        await publish_settlement_result(
            settlementRequestId,
            settlementBatchId,
            settlementRetryCount
        )

        return {}

    @worker.task(
        task_type="flag-settlement-manual-followup"
    )
    async def flag_settlement_manual_followup(
        settlementBatchId: str
    ):
        batch = SETTLEMENT_BATCHES[settlementBatchId]
        batch["status"] = "MANUAL_FOLLOWUP_REQUIRED"

        for order_id in batch["orders"]:
            PENDING_SETTLEMENTS[order_id]["status"] = (
                "MANUAL_FOLLOWUP_REQUIRED"
            )

        logger.warning(
            "Manual settlement follow-up required for %s",
            settlementBatchId
        )

        return {
            "settlementStatus": "MANUAL_FOLLOWUP_REQUIRED"
        }

    logger.info("Functionality 2 worker started.")

    await worker.work()


if __name__ == "__main__":
    asyncio.run(main())
