# Simplified Trading Bot — Binance USDT-M Futures Testnet

A small, structured Python CLI that places MARKET and LIMIT orders (plus a
bonus STOP_MARKET type) on Binance Futures Testnet, with input validation,
structured logging, and clean error handling.

## Project structure

```
trading_bot/
  bot/
    __init__.py
    client.py          # Signed REST client wrapper (HMAC-SHA256 auth)
    orders.py           # Order placement logic
    validators.py        # CLI input validation
    logging_config.py    # Rotating file + console logging
  cli.py                 # CLI entry point (argparse)
  README.md
  requirements.txt
  trading_bot.log        # created on first run
```

## 1. Setup steps

### 1.1 Create a Futures Testnet account & API key

Binance has been consolidating Futures Testnet ("Demo Trading") onto a
newer domain during 2026. Use whichever of these is currently active for
your account:

1. Go to **https://testnet.binancefuture.com** (legacy portal) and log in
   with GitHub, or **https://demo.binance.com/en/futures** (newer "Demo
   Trading" portal) if the legacy one redirects you there.
2. This is a **separate account** from your real Binance account — no
   real funds are ever involved.
3. Open the **API Key** section and generate a new key/secret pair.
4. Copy the **API Key** and **Secret Key** — the secret is only shown once.

### 1.2 Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 1.3 Configure credentials

Set your keys as environment variables (preferred — keeps secrets out of
shell history and out of the repo):

```bash
export BINANCE_TESTNET_API_KEY="your_api_key"
export BINANCE_TESTNET_API_SECRET="your_api_secret"
```

On Windows (PowerShell):
```powershell
$env:BINANCE_TESTNET_API_KEY="your_api_key"
$env:BINANCE_TESTNET_API_SECRET="your_api_secret"
```

Alternatively, pass `--api-key` / `--api-secret` directly on the command
line (less safe — visible in shell history).

### 1.4 Base URL

The task specifies `https://testnet.binancefuture.com`, which is the
default the bot uses. If Binance has migrated your account's REST traffic
to the newer `https://demo-fapi.binance.com` domain and you get connection
or auth errors, override it without touching code:

```bash
export BINANCE_FUTURES_BASE_URL="https://demo-fapi.binance.com"
# or per-run:
python cli.py --base-url https://demo-fapi.binance.com ...
```

## 2. How to run

### Market order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

### Bonus: Stop-Market order
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 65000
```

Every run prints:
1. An **order request summary** (what's about to be sent)
2. The **order response** (orderId, status, executedQty, avgPrice)
3. A clear **success/failure** message

Every request, response, and error is also written to `trading_bot.log`
in the project root (rotates at 2MB, keeps 3 backups).

## 3. Design notes

- **`bot/client.py`** — owns HTTP + HMAC-SHA256 signing only. No CLI or
  business logic, so it's reusable and unit-testable in isolation.
- **`bot/orders.py`** — translates a validated request into the exact
  Binance params for each order type and shapes the response.
- **`bot/validators.py`** — all input checks live here (symbol format,
  side, order type, quantity > 0, price required for LIMIT, stop_price
  required for STOP_MARKET) so `cli.py` stays thin.
- **`cli.py`** — argparse-based entry point; wires validation → client →
  order placement → output, with try/except at each stage.
- **Errors are caught in three places on purpose**: bad user input
  (`ValidationError`), Binance rejecting the request (`BinanceAPIError`,
  e.g. insufficient margin, bad symbol), and network/connectivity issues
  (`BinanceNetworkError`, e.g. timeout/DNS). Each produces a distinct,
  readable message instead of a raw traceback.
- The API signature is never written to the log file (redacted) even
  though it's not itself secret — the API key header value also never
  appears in log output.

## 4. Assumptions

- LIMIT orders use `timeInForce=GTC` (Good-Til-Cancelled), the standard
  default when the assignment didn't specify one.
- Quantity/price precision (`stepSize`/`tickSize` per symbol) is left to
  Binance to validate and reject — a full implementation would fetch
  `/fapi/v1/exchangeInfo` first and round client-side, which is a
  reasonable next step but out of scope for a 60-minute task.
- Only one-way position mode is assumed (no `positionSide` param); Binance
  Testnet accounts default to this mode.
- Only USDT-M Futures (`/fapi/*`) are covered, not COIN-M (`/dapi/*`) or
  Spot, per the task's scope.

## 5. Bonus implemented

- **Third order type**: `STOP_MARKET`, selected via `--type STOP_MARKET
  --stop-price <price>`, following the same validation/logging/output
  path as MARKET and LIMIT.

## 6. Sample log output

See `trading_bot.log` after running the two example commands above — it
will contain one MARKET and one LIMIT order's full request/response/result
trail, timestamped and formatted as `timestamp | level | module | message`.
