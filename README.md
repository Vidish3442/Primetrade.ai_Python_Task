# Binance Futures Testnet Trading Bot

A small Python CLI application for placing `MARKET` and `LIMIT` orders on Binance Futures Testnet USDT-M.

## Features

- Places `BUY` and `SELL` orders on Binance Futures Testnet
- Supports `MARKET` and `LIMIT` order types
- Validates CLI input before sending requests
- Separates CLI, validation, order service, and Binance API client layers
- Logs API requests, responses, dry runs, validation errors, and API/network errors
- Includes a `--dry-run` mode for local validation without sending an order

## Project Structure

```text
trading_bot/
  bot/
    client.py
    orders.py
    validators.py
    logging_config.py
    exceptions.py
  cli.py
README.md
requirements.txt
.env.example
sample_logs/
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create Binance Futures Testnet credentials at:

```text
https://testnet.binancefuture.com
```

4. Copy `.env.example` to `.env` and fill in your testnet credentials.

```text
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

## Run Examples

Market buy:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Limit sell:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000
```

Dry run without credentials:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

Use a custom log file:

```bash
python -m trading_bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
```

## Output

The CLI prints:

- order request summary
- response details: `orderId`, `status`, `executedQty`, `avgPrice`, `symbol`, `side`, `type`
- success or failure message

Logs are written to `logs/trading_bot.log` by default. Sanitized sample logs are included in `sample_logs/`.

## Assumptions

- Python 3.10 or newer is used.
- Orders are for Binance USDT-M Futures Testnet.
- `LIMIT` orders use `timeInForce=GTC`.
- API signatures are never printed directly; log entries mask the `signature` value.
- The included `sample_logs` files are sanitized examples. Real order logs will be generated when the CLI is run with valid Binance Futures Testnet credentials.
