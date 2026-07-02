#!/usr/bin/env python3
"""
CLI entry point for the simplified Binance Futures Testnet trading bot.

Examples
--------
Market order:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

Limit order:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000

Bonus - stop-market order:
    python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --stop-price 65000

Credentials are read from environment variables by default:
    BINANCE_TESTNET_API_KEY
    BINANCE_TESTNET_API_SECRET
(or pass --api-key / --api-secret explicitly -- see README for why env vars
are preferred).
"""

import argparse
import os
import sys

from bot.client import BinanceAPIError, BinanceNetworkError, DEFAULT_BASE_URL, FuturesTestnetClient
from bot.logging_config import get_logger
from bot.orders import place_order
from bot.validators import ValidationError, build_order_request

logger = get_logger("cli")


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET / LIMIT / STOP_MARKET orders on Binance USDT-M Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET", "market", "limit", "stop_market"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument("--price", help="Limit price (required for LIMIT orders)")
    parser.add_argument("--stop-price", dest="stop_price", help="Stop trigger price (required for STOP_MARKET orders)")

    parser.add_argument(
        "--base-url",
        default=os.environ.get("BINANCE_FUTURES_BASE_URL", DEFAULT_BASE_URL),
        help=f"API base URL (default: {DEFAULT_BASE_URL}, override via BINANCE_FUTURES_BASE_URL)",
    )
    parser.add_argument("--api-key", default=os.environ.get("BINANCE_TESTNET_API_KEY"), help="Overrides env var")
    parser.add_argument("--api-secret", default=os.environ.get("BINANCE_TESTNET_API_SECRET"), help="Overrides env var")

    return parser.parse_args(argv)


def print_summary(request) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol   : {request.symbol}")
    print(f"  Side     : {request.side}")
    print(f"  Type     : {request.order_type}")
    print(f"  Quantity : {request.quantity}")
    if request.price is not None:
        print(f"  Price    : {request.price}")
    if request.stop_price is not None:
        print(f"  Stop Px  : {request.stop_price}")
    print("------------------------------\n")


def print_result(result) -> None:
    if result.success:
        print("Order placed successfully")
        print(f"  Order ID      : {result.order_id}")
        print(f"  Status        : {result.status}")
        print(f"  Executed Qty  : {result.executed_qty}")
        print(f"  Avg Price     : {result.avg_price}")
    else:
        print("Order FAILED")
        print(f"  Reason: {result.error_message}")


def main(argv=None) -> int:
    args = parse_args(argv)

    # --- Step 1: validate input ---
    try:
        request = build_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"Input error: {exc}")
        return 1

    print_summary(request)

    # --- Step 2: build client ---
    try:
        client = FuturesTestnetClient(
            api_key=args.api_key,
            api_secret=args.api_secret,
            base_url=args.base_url,
        )
    except ValueError as exc:
        logger.error("Client setup failed: %s", exc)
        print(f"Configuration error: {exc}")
        return 1

    # --- Step 3: place order ---
    try:
        result = place_order(client, request)
    except (BinanceAPIError, BinanceNetworkError) as exc:
        # place_order() already catches these internally, but this is a
        # safety net in case future refactors let one slip through.
        logger.error("Unhandled order error: %s", exc)
        print(f"Order FAILED\n  Reason: {exc}")
        return 1

    print_result(result)
    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
