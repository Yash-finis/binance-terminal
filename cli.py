"""
cli.py — Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY  --order_type MARKET --quantity 0.01
  python cli.py --symbol BTCUSDT --side SELL --order_type LIMIT  --quantity 0.01 --price 30000
"""

import argparse
import sys
from typing import Optional

from binance.exceptions import BinanceAPIException, BinanceRequestException

from bot.client import BinanceFuturesClient
from bot.logging_config import get_logger, setup_logging
from bot.orders import place_order
from bot.validators import validate_all

# Initialise logging as early as possible
setup_logging()
logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place MARKET or LIMIT orders on Binance USDT-M Futures Testnet.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market buy
  python cli.py --symbol BTCUSDT --side BUY --order_type MARKET --quantity 0.01

  # Limit sell
  python cli.py --symbol BTCUSDT --side SELL --order_type LIMIT --quantity 0.01 --price 30000
        """,
    )
    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol, e.g. BTCUSDT.",
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL.",
    )
    parser.add_argument(
        "--order_type",
        required=True,
        choices=["MARKET", "LIMIT"],
        type=str.upper,
        help="Order type: MARKET or LIMIT.",
    )
    parser.add_argument(
        "--quantity",
        required=True,
        type=float,
        help="Order quantity (must be positive).",
    )
    parser.add_argument(
        "--price",
        required=False,
        type=float,
        default=None,
        help="Limit price — required for LIMIT orders, omit for MARKET.",
    )
    return parser


def _print_request_summary(params: dict) -> None:
    print("\n" + "=" * 55)
    print("  ORDER REQUEST SUMMARY")
    print("=" * 55)
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params["price"] is not None:
        print(f"  Price      : {params['price']}")
    print("=" * 55)


def _print_order_result(result: dict) -> None:
    print("\n" + "-" * 55)
    print("  ORDER RESPONSE")
    print("-" * 55)
    print(f"  Order ID     : {result.get('orderId')}")
    print(f"  Symbol       : {result.get('symbol')}")
    print(f"  Side         : {result.get('side')}")
    print(f"  Type         : {result.get('type')}")
    print(f"  Status       : {result.get('status')}")
    print(f"  Orig Qty     : {result.get('origQty')}")
    print(f"  Executed Qty : {result.get('executedQty')}")
    avg = result.get("avgPrice")
    if avg and float(avg) > 0:
        print(f"  Avg Price    : {avg}")
    lim = result.get("price")
    if lim and float(lim) > 0:
        print(f"  Limit Price  : {lim}")
    tif = result.get("timeInForce")
    if tif:
        print(f"  Time In Force: {tif}")
    print("-" * 55)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(argv: Optional[list] = None) -> int:
    """
    Parse arguments, validate them, place the order, and print results.

    Returns:
        0 on success, 1 on failure.
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    # --- Validate inputs ---
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValueError as exc:
        print(f"\n[ERROR] Validation failed: {exc}", file=sys.stderr)
        logger.error("Validation error: %s", exc)
        return 1

    _print_request_summary(params)

    # --- Initialise client ---
    try:
        client = BinanceFuturesClient()
    except ValueError as exc:
        print(f"\n[ERROR] Client initialisation failed: {exc}", file=sys.stderr)
        logger.error("Client init error: %s", exc)
        return 1

    # --- Place order ---
    try:
        result = place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except BinanceAPIException as exc:
        msg = f"Binance API error [{exc.status_code}]: {exc.message}"
        print(f"\n[FAILURE] {msg}", file=sys.stderr)
        logger.error(msg)
        return 1
    except BinanceRequestException as exc:
        msg = f"Network/request error: {exc}"
        print(f"\n[FAILURE] {msg}", file=sys.stderr)
        logger.error(msg)
        return 1

    _print_order_result(result)
    print("\n  ✅  Order placed successfully!\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
