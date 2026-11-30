# Camunda 8 Python Service Workers

External Python job workers (`pyzeebe`) that execute the automated service tasks for the Bristol Regional Food Network marketplace processes.

> **Why Camunda 8 Run locally?** Students have the Analyst role on the shared UWE Camunda SaaS cluster and cannot create Zeebe API clients. Running **Camunda 8 Run** locally gives you a full Zeebe engine, Operate, Tasklist, and built-in connectors with zero API key setup — and works offline for the live demo.

## Start Camunda 8 Run (Local Engine)

1. Download and unzip the **Camunda 8 Getting Started Package** (includes Camunda 8 Run + Desktop Modeler).
2. Run `camunda-start.bat` (Windows) or `./camunda-start.sh` (macOS/Linux).
3. Open Operate/Tasklist at `http://localhost:8080/operate` (`demo` / `demo`).
4. In Desktop Modeler, open and deploy the BPMNs, DMN, and Forms from `camunda/order-checkout/` and `camunda/payment-processing/` to `http://localhost:26500` (No Auth).

## Functionality 1: Order and Checkout

### Run the Python Worker

```bash
cd services
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python f1_worker.py
```

By default, `f1_worker.py` connects to local Camunda 8 Run (`localhost:26500`) — no `.env` file is required unless you switch `LOCAL_MODE=false` for SaaS.

### Trigger an Order (Second Terminal)

Because Functionality 1 starts with a Message Start Event (`Customer order placed`), trigger instances with `start_checkout.py` instead of clicking **Start instance** in Modeler:

```bash
cd services
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Happy path (apple-box x5)
python start_checkout.py

# Stock shortage path (apple-box x25 -> triggers DMN shortage + amend form)
python start_checkout.py --shortage

# Order creation failure & 3-attempt retry
python start_checkout.py --fail-order

# Multi-vendor basket (apple-box x3 + bread-loaf x2)
python start_checkout.py --multi
```

Open **Operate** (`http://localhost:8080/operate`) to monitor instances and **Tasklist** (`http://localhost:8080/tasklist`) to complete human forms (`demo` / `demo`).

## Functionality 2: Payment Processing

### Run the Python Worker

```bash 
cd services
# Windows: .venv\Scripts\activate
#macOS/Linux: source .venv/bin/activate

python f2_worker.py
```



By default, f2_worker.py connects to local Camunda 8 Run (localhost:26500). Keep f1_worker.py running alongside it to handle stock reservation releases.

Trigger a Payment (Separate Terminal)

Because Functionality 2 starts with a Message Start Event (Payment requested), trigger instances with start_payment.py:




```bash
cd services
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# Happy path
python start_payment.py

# Declined payment (untick retry to cancel)
python start_payment.py --payment decline

# Payment failure followed by successful retry
python start_payment.py --payment decline-once

# Payment service unavailable (2-minute timeout)
python start_payment.py --payment unavailable

# Producer notification failure and successful retry
python start_payment.py --notification fail-once

# Producer notification failure requiring manual follow-up
python start_payment.py --notification fail
```



Open Operate (http://localhost:8080/operate) to monitor process instances and Tasklist (http://localhost:8080/tasklist) to complete payment retry or cancellation forms (demo / demo).

Test Weekly Settlements

Stop the F2 worker and select a settlement scenario before restarting it (Windows PowerShell):



```bash
# Happy path
$env:SETTLEMENT_SCENARIO = "success"

# Settlement failure followed by successful retry
$env:SETTLEMENT_SCENARIO = "fail-once"

# Settlement failure requiring manual follow-up
$env:SETTLEMENT_SCENARIO = "fail"
```



Restart the F2 worker and trigger a successful payment using start_payment.py to create a pending settlement.

In Desktop Modeler, temporarily change the Weekly settlement due timer from R/P7D to R1/PT30S and redeploy. Use a different temporary timer value for subsequent tests to trigger a new deployment.

Open Tasklist (http://localhost:8080/tasklist) to complete the failed settlement review form and select whether to retry or require manual follow-up.

Open Operate (http://localhost:8080/operate) to verify that the process reaches the correct end event. Enable Completed instances to view finished processes.

Reset After Testing

Restore the weekly settlement timer to R/P7D and redeploy.

Reset $env:SETTLEMENT_SCENARIO = "success" before restarting the worker.

Note: Pending settlements are currently stored in memory and are cleared when the F2 worker restarts.

Windows PowerShell Alternative

If virtual environment activation is blocked, run the scripts directly:


```bash
.\.venv\Scripts\python.exe f2_worker.py
.\.venv\Scripts\python.exe start_payment.py
```