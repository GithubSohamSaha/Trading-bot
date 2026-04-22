#!/usr/bin/env python3
"""
cli.py — Trading Bot CLI entry point

Usage examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 3500

  # Test connectivity only
  python cli.py --ping
"""

import argparse
import sys

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.orders import place_limit_order, place_market_order
from bot.validators import ValidationError, validate_all

logger = setup_logger("trading_bot.cli")

from dotenv import load_dotenv
load_dotenv()

# ─── Pretty printers ────────────────────────────────────────────────────────

def print_separator(char: str = "─", width: int = 55) -> None:
    print(char * width)


def print_request_summary(params: dict) -> None:
    print_separator()
    print("  ORDER REQUEST SUMMARY")
    print_separator()
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params.get("price"):
        print(f"  Price      : {params['price']}")
    print_separator()


def print_response_summary(response: dict) -> None:
    print_separator()
    print("  ORDER RESPONSE")
    print_separator()
    print(f"  Order ID   : {response.get('orderId')}")
    print(f"  Symbol     : {response.get('symbol')}")
    print(f"  Side       : {response.get('side')}")
    print(f"  Type       : {response.get('type')}")
    print(f"  Orig Qty   : {response.get('origQty')}")
    print(f"  Exec Qty   : {response.get('executedQty')}")
    print(f"  Avg Price  : {response.get('avgPrice')}")
    print(f"  Price      : {response.get('price')}")
    print(f"  Status     : {response.get('status')}")
    print(f"  TIF        : {response.get('timeInForce')}")
    print_separator()


# ─── Argument parser ─────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet — simplified trading bot",
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "--ping",
        action="store_true",
        help="Test connectivity to Binance Futures Testnet and exit.",
    )
    parser.add_argument(
        "--symbol", "-s",
        type=str,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL"],
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", "-t",
        dest="order_type",
        type=str,
        choices=["MARKET", "LIMIT"],
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument(
        "--quantity", "-q",
        type=str,
        help="Order quantity (base asset units)",
    )
    parser.add_argument(
        "--price", "-p",
        type=str,
        default=None,
        help="Limit price (required for LIMIT orders)",
    )

    return parser


# ─── Main ────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── Initialise client ────────────────────────────────────────────────────
    try:
        binance = BinanceClient()
    except EnvironmentError as exc:
        logger.error("Client initialisation failed: %s", exc)
        print(f"\n[ERROR] {exc}\n")
        sys.exit(1)

    client = binance.get_client()

    # ── Connectivity ping ────────────────────────────────────────────────────
    if args.ping:
        ok = binance.test_connectivity()
        if ok:
            print("\n[OK] Binance Futures Testnet is reachable.\n")
            sys.exit(0)
        else:
            print("\n[FAIL] Could not reach Binance Futures Testnet.\n")
            sys.exit(1)

    # ── Require order arguments ──────────────────────────────────────────────
    required = ["symbol", "side", "order_type", "quantity"]
    missing = [f"--{f}" if f != "order_type" else "--type" for f in required if not getattr(args, f)]
    if missing:
        parser.error(f"The following arguments are required: {', '.join(missing)}")

    # ── Validate input ───────────────────────────────────────────────────────
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.warning("Input validation failed: %s", exc)
        print(f"\n[VALIDATION ERROR] {exc}\n")
        sys.exit(1)

    print_request_summary(params)

    # ── Place order ──────────────────────────────────────────────────────────
    try:
        if params["order_type"] == "MARKET":
            response = place_market_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
            )
        else:  # LIMIT
            response = place_limit_order(
                client=client,
                symbol=params["symbol"],
                side=params["side"],
                quantity=params["quantity"],
                price=params["price"],
            )
    except RuntimeError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n[FAILED] Order could not be placed.\n  Reason: {exc}\n")
        sys.exit(1)

    # ── Print result ─────────────────────────────────────────────────────────
    print_response_summary(response)
    print(f"\n[SUCCESS] {params['order_type']} {params['side']} order placed successfully!\n")


if __name__ == "__main__":
    main()
