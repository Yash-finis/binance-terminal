# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application that places **MARKET** and **LIMIT** orders on the [Binance USDT-M Futures Testnet](https://testnet.binancefuture.com).

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance Futures client wrapper
│   ├── orders.py            # Order placement logic & response parsing
│   ├── validators.py        # CLI input validation
│   └── logging_config.py   # File + console logging setup
├── cli.py                   # CLI entry point (argparse)
├── trading_bot.log          # Sample log file (MARKET + LIMIT orders)
├── requirements.txt
└── README.md
```

---

## Requirements

| Requirement | Version |
|-------------|---------|
| Python      | ≥ 3.9   |
| python-binance | ≥ 1.0.19 |
| requests    | ≥ 2.31  |

---

## Setup

### 1 · Cmd path

```bash
cd trading_bot
```

### 2 · Create and activate a virtual environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3 · Install dependencies

```bash
pip install -r requirements.txt
```

### 4 · Register on Binance Futures Testnet

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com).
2. Sign up / log in with a GitHub account.
3. Navigate to **API Management** and generate a key pair.
4. Copy your **API Key** and **Secret Key**.

### 5 · Set API credentials as environment variables

**macOS / Linux (bash/zsh):**
```bash
export BINANCE_TESTNET_API_KEY="your_api_key_here"
export BINANCE_TESTNET_API_SECRET="your_api_secret_here"
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_TESTNET_API_KEY  = "your_api_key_here"
$env:BINANCE_TESTNET_API_SECRET = "your_api_secret_here"
```


---

## Running the Bot

All commands are run from the `trading_bot/` root directory.

### MARKET order — BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --order_type MARKET --quantity 0.01
```

### MARKET order — SELL

```bash
python cli.py --symbol ETHUSDT --side SELL --order_type MARKET --quantity 0.1
```

### LIMIT order — SELL

```bash
python cli.py --symbol BTCUSDT --side SELL --order_type LIMIT --quantity 0.01 --price 30000
```

### LIMIT order — BUY

```bash
python cli.py --symbol BTCUSDT --side BUY --order_type LIMIT --quantity 0.05 --price 25000
```

### Help / usage

```bash
python cli.py --help
```

---

## Sample CLI Output

```
=======================================================
  ORDER REQUEST SUMMARY
=======================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
=======================================================

-------------------------------------------------------
  ORDER RESPONSE
-------------------------------------------------------
  Order ID     : 3158060709
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.010
  Executed Qty : 0.010
  Avg Price    : 93412.50000
-------------------------------------------------------

  ✅  Order placed successfully!
```

---

## Logging

Every run appends structured log entries to **`trading_bot.log`** in the project root.

```
2025-04-21 02:11:04 | INFO  | bot.client | BinanceFuturesClient initialised (testnet=True)
2025-04-21 02:11:04 | INFO  | bot.orders | order_request | type=MARKET symbol=BTCUSDT side=BUY quantity=0.01
2025-04-21 02:11:05 | INFO  | bot.client | MARKET order response | { ... full response dict ... }
2025-04-21 02:11:05 | INFO  | bot.orders | order_result | { ... parsed fields ... }
```

The log file rotates at 5 MB (max 3 backups kept).  
Console output is restricted to `WARNING` and above so the CLI stays readable.

---

## Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Missing / bad symbol | Validation error printed; process exits with code 1 |
| Wrong side or order type | Validation error printed; process exits with code 1 |
| Negative quantity | Validation error printed; process exits with code 1 |
| LIMIT order without price | Validation error printed; process exits with code 1 |
| MARKET order with price | Validation error printed; process exits with code 1 |
| Missing API credentials | Clear message; process exits with code 1 |
| Binance API error (e.g. -1121 Invalid symbol) | Error code + message printed and logged |
| Network failure | Request exception printed and logged |

---

## Assumptions

- Only **USDT-M Futures Testnet** is supported (base URL: `https://testnet.binancefuture.com`).
- Credentials are supplied via environment variables (`BINANCE_TESTNET_API_KEY` / `BINANCE_TESTNET_API_SECRET`).
- LIMIT orders use **GTC** (Good Till Cancel) time-in-force by default.
- Quantity precision and minimum notional value must satisfy the symbol's exchange filters (check testnet exchange info for exact limits).
- The bot does not manage open positions or cancel existing orders.

---

## Architecture

```
cli.py  ──►  validators.py   (input validation)
        ──►  orders.py        (place_order dispatcher)
                ──►  client.py  (BinanceFuturesClient)
                         ──►  python-binance  ──►  Binance Testnet REST API
```

Each layer has a single responsibility:

- **`validators.py`** — pure functions, no I/O, no side-effects.
- **`client.py`** — all API communication; logs raw requests + responses.
- **`orders.py`** — calls client methods; parses + returns structured dicts.
- **`cli.py`** — user-facing I/O only; delegates everything else.
