# Camunda 8 Python Service Workers

External Python job workers (`pyzeebe`) that execute the automated service tasks for the Bristol Regional Food Network marketplace processes.

> **Note:** Workers run externally (locally during development/demos, or in a container/server in production) and connect out to Camunda 8 SaaS over gRPC. Keep this folder outside `camunda/` so Web Modeler sync stays limited to BPMN, DMN, and Form artefacts.

## Setup

```bash
cd services
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env` with a Zeebe API client from Camunda Console (`Cluster -> API -> Create new client`). Never commit `.env`.

## Running Functionality 1 Worker

```bash
python f1_worker.py
```

The worker registers handlers for all 8 Functionality 1 job types:
- `identify-producers`
- `determine-delivery-arrangements`
- `reserve-stock`
- `create-marketplace-order`
- `record-order-creation-failure`
- `notify-customer-order-failure`
- `release-stock-reservation`
- `split-producer-order-elements`

## Testing Exception Paths

- **Order creation failure & 3-attempt retry:** Start F1 with `{"simulateOrderFailure": true}`.
- **Stock reservation failure:** Start F1 with `{"simulateReservationFailure": true}`.
- **Multi-item basket:** Pass `basketItems` as a list of `{productId, requestedQuantity}` objects; if omitted, the worker falls back to the top-level `productId` and `requestedQuantity` variables.
