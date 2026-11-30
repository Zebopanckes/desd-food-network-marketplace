
import asyncio
import argparse
import uuid

from pyzeebe import ZeebeClient, create_insecure_channel


async def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--payment",
        choices=[
            "success",
            "decline",
            "decline-once",
            "unavailable"
        ],
        default="success"
    )

    parser.add_argument(
        "--notification",
        choices=["success", "fail-once", "fail"],
        default="success"
    )

    args = parser.parse_args()

    channel = create_insecure_channel(
        grpc_address="localhost:26500"
    )

    client = ZeebeClient(channel)

    order_id = f"ORD-TEST-{uuid.uuid4().hex[:8]}"

    await client.publish_message(
        name="Payment requested",
        correlation_key=order_id,
        variables={
            "orderId": order_id,
            "paymentAmount": 18.50,
            "paymentScenario": args.payment,
            "notificationScenario": args.notification
        }
    )

    print(f"Payment process triggered: {order_id}")


if __name__ == "__main__":
    asyncio.run(main())
