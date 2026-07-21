# Binance Futures Testnet Trading Bot

A small Python CLI for placing **MARKET** and **LIMIT** BUY/SELL orders on Binance USDT-M Futures Testnet. The client uses signed REST calls and is intentionally restricted to `https://testnet.binancefuture.com`.

## Features

- MARKET and LIMIT orders with BUY and SELL sides
- Clear request/response output: `orderId`, `status`, `executedQty`, and `avgPrice`
- Input validation before a request is sent
- Separate client, validation, logging, response-formatting, and CLI layers
- File logs for requests, responses, API errors, and network errors; no secret or signature is logged
- Sample market and limit order logs in `logs/`

## Setup

1. Activate a [Binance Futures Testnet](https://testnet.binancefuture.com) account and generate Futures Testnet API credentials.
2. Create an environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Set testnet credentials for the current PowerShell session:

```powershell
$env:BINANCE_API_KEY = "your_testnet_key"
$env:BINANCE_API_SECRET = "your_testnet_secret"
```

Never use production credentials with this project.

## Run

Market BUY:

```powershell
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Limit SELL:

```powershell
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 130000
```

You can instead pass credentials with `--api-key` and `--api-secret`. Runtime logs go to `logs/trading_bot.log` by default; override this with `--log-file`.

## Assumptions

- The account is USDT-M Futures enabled, in one-way position mode, and funded with test USDT.
- Quantities/prices are checked as positive decimals locally. Binance enforces symbol-specific tick size, lot size, notional, leverage, margin, and account rules.
- LIMIT orders use `GTC`. A successful limit order can return `NEW` with zero executed quantity until it fills.
- Sample log files are redacted illustrative successful testnet runs. Actual response data will differ.

## Layout

```text
bot/client.py          Signed Binance REST wrapper
bot/validators.py      Input validation
bot/orders.py          Response output formatting
bot/logging_config.py  File and console logging
cli.py                 Command-line entry point
logs/                  Example order logs and runtime destination
```
