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

