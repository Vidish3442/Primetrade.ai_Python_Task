"""Command line interface for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv() -> bool:
        return False

from trading_bot.bot.client import BinanceFuturesClient, DEFAULT_BASE_URL
from trading_bot.bot.exceptions import (
    BinanceAPIError,
    ConfigurationError,
    TradingBotError,
    ValidationError,
)
from trading_bot.bot.logging_config import configure_logging
from trading_bot.bot.orders import OrderService
from trading_bot.bot.validators import validate_order_input

LOGGER = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, for example BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to the log file. Defaults to logs/trading_bot.log",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate input and print the request without sending it to Binance.",
    )
    return parser.parse_args()


def print_json(title: str, payload: dict[str, Any]) -> None:
    print(f"\n{title}")
    print(json.dumps(payload, indent=2, sort_keys=True))


def summarize_response(response: dict[str, Any]) -> dict[str, Any]:
    return {
        "orderId": response.get("orderId"),
        "status": response.get("status"),
        "executedQty": response.get("executedQty"),
        "avgPrice": response.get("avgPrice"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
    }


def main() -> int:
    load_dotenv()
    args = parse_args()
    configure_logging(args.log_file)

    try:
        validated = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )

        client = BinanceFuturesClient(
            api_key=os.getenv("BINANCE_API_KEY", "dry-run-key") if args.dry_run else os.getenv("BINANCE_API_KEY"),
            api_secret=os.getenv("BINANCE_API_SECRET", "dry-run-secret") if args.dry_run else os.getenv("BINANCE_API_SECRET"),
            base_url=os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL),
        )
        service = OrderService(client)
        request_payload = service.build_order_payload(validated)
        print_json("Order request summary:", request_payload)

        if args.dry_run:
            LOGGER.info("dry_run_order payload=%s", request_payload)
            print("\nSuccess: dry run completed. No order was sent.")
            return 0

        response = service.place_order(validated)
        print_json("Order response details:", summarize_response(response))
        print("\nSuccess: order placed on Binance Futures Testnet.")
        return 0

    except ValidationError as exc:
        LOGGER.error("validation_error message=%s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 2
    except (ConfigurationError, BinanceAPIError) as exc:
        LOGGER.error("order_failed message=%s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 1
    except TradingBotError as exc:
        LOGGER.error("trading_bot_error message=%s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        LOGGER.exception("unexpected_error")
        print(f"Failure: unexpected error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
