# Operational BPMN

Detailed end-to-end BPMN models for the two agreed major functionalities (Sprint 2).

## How to run (Local Camunda 8 Run + Python workers)

1. **Download Camunda 8 Getting Started**: Download and unzip the **Camunda 8 Getting Started** bundle (includes **Camunda 8 Run** and **Desktop Modeler**).
2. **Start Camunda 8 Run**: Run `camunda-start.bat` (Windows) or `./camunda-start.sh` (macOS/Linux) from the extracted bundle so Zeebe is listening on `localhost:26500` and Operate/Tasklist on `http://localhost:8080` (`demo` / `demo`).
3. **Deploy the models**: In Desktop Modeler, open and deploy all BPMNs, DMN, and Forms from `camunda/order-checkout/` and `camunda/payment-processing/` to `http://localhost:26500` (No Auth).
4. **Run `start.bat`**: From the repository root on Windows, double-click `start.bat` or run `.\start.bat` in a terminal.

### What `start.bat` runs

- Sets up `services\.venv` and installs `services\requirements.txt` automatically on first run.
- Starts both Python job workers in separate windows: `f1_worker.py` (Order & Checkout) and `f2_worker.py` (Payment & Settlement).
- Opens **Operate** (`http://localhost:8080/operate`) and **Tasklist** (`http://localhost:8080/tasklist`) in your browser.
- Launches an interactive demo menu (`1`–`9`) that runs `start_checkout.py` and `start_payment.py` scenarios (happy path, stock shortage, order retry, multi-vendor basket, payment decline/retry/timeout, and notification failure). Press `0` to exit the menu while leaving the worker windows running.

For manual worker commands, macOS/Linux steps, or weekly settlement testing, see [services/README.md](../services/README.md).

## Running in Camunda (Play / Test mode — optional manual walkthrough)

As an alternative to running the local Python workers (`services/f1_worker.py` and `services/f2_worker.py`, launched via `start.bat` against local Camunda 8 Run), you can step through the processes manually in Web Modeler Play/Test mode.

Upload both folders' BPMNs, forms and DMN into one Web Modeler project. For the checkout-to-payment handoff, deploy both processes to the same Camunda 8.9 cluster and default tenant, with the built-in Message Send connector enabled. The forms and the DMN are linked by ID (`formId`, `decisionId`) and must also be deployed.

In Play/Test mode, example data supplies suggested variables when you manually start instances, complete jobs or publish messages, instead of using the external Python Zeebe workers in `services/`.

### Order and checkout

- Starting with empty variables `{}` (or with the start event's example data) defaults to `apple-box`, quantity `5` (`BASKET-1001`, `CUST-001`), which passes the stock check. Do not pass `sufficientStock` at start—the DMN computes and overwrites `sufficientStock`.
- To test the shortage path, start with `requestedQuantity` above the demo stock (`apple-box` 20, `bread-loaf` 10), or use any other `productId` to test an unavailable item.
- The decision `check-stock-availability` uses hit policy FIRST. Choosing to remove an unavailable item sets `productId` to `remaining-basket-items` and `requestedQuantity` to `0`, which passes so remaining multi-vendor items can proceed; negative quantities fail.
- "Create marketplace order" must return `orderId` and a positive `paymentAmount`; its example output provides both.
- The "Payment requested" end event uses Camunda's [Message Send connector](https://docs.camunda.io/docs/8.9/components/connectors/out-of-the-box-connectors/message-send/) in correlate mode. It sends the order IDs, amount and producer sub-orders to F2's "Payment requested" message start and stores the receipt in `paymentHandoff`. A missing receiver raises an incident instead of discarding the message.
- A message arrow does not link Play deployment dependencies. Do not assume playing F1 alone deploys F2 into that isolated environment. For the real handoff both must be deployed in the same environment; mocking/completing the connector job without executing it does not start F2. F2 can also be played independently with its start example data.

### Payment and settlement

- Starting F2 independently with empty variables `{}` (or with the start event's example data) defaults to `ORD-1001`, `paymentAmount` `18.5`, and demo `orderProducers`; when triggered by F1's Message Send connector, all checkout variables pass through directly.
- "Send payment request" generates `paymentRequestId` (`PAY-<orderId>-<attempt>`) before sending, and exposes it after completion. The payment service must echo it as the correlation key for the "Payment result" message.
- After completing the send task in Play/Test, use the publish-message action on "Payment result received", not the gateway, with `{"paymentSuccessful": true, "paymentReference": "TXN-5001"}` and the current `paymentRequestId`.
- To test a decline, publish "Payment result" with that `paymentRequestId` as the correlation key and variables like `{"paymentSuccessful": false, "paymentFailureReason": "Card declined"}`.
- Response flags accept booleans or the strings `"true"`/`"false"` and are normalized to booleans. Missing/invalid flags raise an explicit incident rather than silently taking "No". Retrying clears the previous result and failure reason and uses a new correlation key.
- If no matching message arrives within 2 minutes, the timeout route runs. A real payment service should buffer early replies with a positive message TTL so they are not lost before the catch event is active.
- "Calculate 5% commission" and "Calculate producer allocation" run automatically as FEEL script tasks, producing `commissionAmount`, `producerNetTotal` and penny-exact `producerAllocations`.
- Because Camunda Play only displays a Play button on the first start event in a process, test the weekly settlement branch in Play by starting an instance and using **Modify → Add token** on "Retrieve pending settlements" (completing it applies defaults `pendingSettlementsFound: true` and `settlementBatchId: "SETTLEMENT-2026-W47"`, or pass `{"pendingSettlementsFound": false}` to test "No settlements due"). "Initiate weekly producer settlements" prepares `settlementRequestId` (`SET-<settlementBatchId>-<attempt>`) before sending. Publish "Settlement result" with that key and `{"settlementSuccessful": true}` or `{"settlementSuccessful": false, "settlementFailureReason": "..."}`.
