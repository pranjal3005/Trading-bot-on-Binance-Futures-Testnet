"""CLI entry point for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import os
import sys

from bot.client import BinanceAPIError, BinanceFuturesClient, BinanceNetworkError
from bot.logging_config import configure_logging
from bot.orders import order_response_summary
from bot.validators import ValidationError, validate_order


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Place an order on Binance USDT-M Futures Testnet.")
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", dest="order_type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Positive order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required positive price for LIMIT orders")
    parser.add_argument("--api-key", default=os.getenv("BINANCE_API_KEY"), help="Or set BINANCE_API_KEY")
    parser.add_argument("--api-secret", default=os.getenv("BINANCE_API_SECRET"), help="Or set BINANCE_API_SECRET")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Destination for request/response logs")
    parser.add_argument("--verbose", action="store_true", help="Show debug-level details in the console")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    logger = configure_logging(args.log_file, args.verbose)
    try:
        order = validate_order(args.symbol, args.side, args.order_type, args.quantity, args.price)
        if not args.api_key or not args.api_secret:
            raise ValidationError("API credentials are required. Set BINANCE_API_KEY and BINANCE_API_SECRET.")
        print("Order request summary:")
        print(f"  symbol: {order.symbol}")
        print(f"  side: {order.side}")
        print(f"  type: {order.order_type}")
        print(f"  quantity: {order.quantity}")
        if order.price is not None:
            print(f"  price: {order.price}")
        response = BinanceFuturesClient(args.api_key, args.api_secret).place_order(order.symbol, order.side, order.order_type, order.quantity, order.price)
        print(order_response_summary(response))
        print("SUCCESS: Order accepted by Binance Futures Testnet.")
        return 0
    except ValidationError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"FAILURE: Invalid input. {exc}", file=sys.stderr)
    except BinanceAPIError as exc:
        logger.error("Binance rejected the order: %s", exc)
        print(f"FAILURE: {exc}", file=sys.stderr)
    except BinanceNetworkError as exc:
        logger.error("Network failure: %s", exc)
        print(f"FAILURE: {exc}", file=sys.stderr)
    except Exception as exc:
        logger.exception("Unexpected failure: %s", exc)
        print(f"FAILURE: Unexpected error: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
