"""Trigger Functionality 1 by publishing the 'Customer order placed' message.

Usage:
  python start_checkout.py               # Happy path (apple-box x5)
  python start_checkout.py --shortage    # Stock shortage path (apple-box x25)
  python start_checkout.py --fail-order  # Order creation failure & 3-attempt retry
  python start_checkout.py --multi       # Multi-vendor basket (apple-box + bread-loaf)
"""

import argparse
import asyncio
import os
import uuid

from dotenv import load_dotenv
from pyzeebe import (
    ZeebeClient,
    create_camunda_cloud_channel,
    create_insecure_channel,
)

load_dotenv()


def build_channel():
    local_mode = os.environ.get("LOCAL_MODE", "true").lower() != "false"
    if local_mode:
        address = os.environ.get("ZEEBE_ADDRESS", "localhost:26500")
        return create_insecure_channel(grpc_address=address)

    return create_camunda_cloud_channel(
        client_id=os.environ["ZEEBE_CLIENT_ID"],
        client_secret=os.environ["ZEEBE_CLIENT_SECRET"],
        cluster_id=os.environ["ZEEBE_CLUSTER_ID"],
        region=os.environ.get("ZEEBE_REGION", "bru-2"),
    )


async def main() -> None:
    parser = argparse.ArgumentParser(description="Start a Functionality 1 checkout instance.")
    parser.add_argument("--shortage", action="store_true", help="Trigger stock shortage path (qty 25)")
    parser.add_argument("--fail-order", action="store_true", help="Simulate order creation failure")
    parser.add_argument("--multi", action="store_true", help="Send a multi-vendor basket")
    args = parser.parse_args()

    basket_id = f"BASKET-{uuid.uuid4().hex[:6].upper()}"
    variables = {
        "basketId": basket_id,
        "customerId": "CUST-001",
        "productId": "apple-box",
        "requestedQuantity": 25 if args.shortage else 5,
    }

    if args.multi:
        variables["basketItems"] = [
            {"productId": "apple-box", "requestedQuantity": 3},
            {"productId": "bread-loaf", "requestedQuantity": 2},
        ]

    if args.fail_order:
        variables["simulateOrderFailure"] = True

    channel = build_channel()
    client = ZeebeClient(channel)

    await client.publish_message(
        name="Customer order placed",
        correlation_key="",
        variables=variables,
    )
    print(f"Published 'Customer order placed' for {basket_id}: {variables}")


if __name__ == "__main__":
    asyncio.run(main())
