"""
Order placement logic.

Provides a high-level interface that calls the BinanceFuturesClient,
parses the raw API response, and returns a clean OrderResult dict.
Both BUY and SELL are supported for MARKET and LIMIT order types.
"""

from typing import Any, Dict, Optional

from bot.client import BinanceFuturesClient
from bot.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Structured result type (plain dict for simplicity / no extra deps)
# ---------------------------------------------------------------------------

def _parse_response(raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract the most useful fields from a Binance futures order response.

    Args:
        raw: Raw dict returned by the Binance API.

    Returns:
        Dict with keys: orderId, symbol, side, type, status,
        origQty, executedQty, avgPrice, price, timeInForce, updateTime.
    """
    return {
        "orderId": raw.get("orderId"),
        "symbol": raw.get("symbol"),
        "side": raw.get("side"),
        "type": raw.get("type"),
        "status": raw.get("status"),
        "origQty": raw.get("origQty"),
        "executedQty": raw.get("executedQty"),
        "avgPrice": raw.get("avgPrice"),          # filled avg price
        "price": raw.get("price"),                # limit price (0 for MARKET)
        "timeInForce": raw.get("timeInForce"),
        "updateTime": raw.get("updateTime"),
    }


# ---------------------------------------------------------------------------
# Public order functions
# ---------------------------------------------------------------------------

def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
) -> Dict[str, Any]:
    """
    Place a MARKET order and return a structured result.

    Args:
        client: Initialised BinanceFuturesClient.
        symbol: Trading pair (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        quantity: Quantity to trade.

    Returns:
        Parsed order result dict.

    Raises:
        Any exception raised by the client layer.
    """
    logger.info(
        "order_request | type=MARKET symbol=%s side=%s quantity=%s",
        symbol, side, quantity,
    )
    raw = client.place_market_order(
        symbol=symbol, side=side, quantity=quantity)
    result = _parse_response(raw)
    logger.info("order_result | %s", result)
    return result


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> Dict[str, Any]:
    """
    Place a LIMIT order and return a structured result.

    Args:
        client: Initialised BinanceFuturesClient.
        symbol: Trading pair (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        quantity: Quantity to trade.
        price: Limit price.
        time_in_force: 'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        Parsed order result dict.

    Raises:
        Any exception raised by the client layer.
    """
    logger.info(
        "order_request | type=LIMIT symbol=%s side=%s quantity=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )
    raw = client.place_limit_order(
        symbol=symbol,
        side=side,
        quantity=quantity,
        price=price,
        time_in_force=time_in_force,
    )
    result = _parse_response(raw)
    logger.info("order_result | %s", result)
    return result


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Unified entry point — dispatches to the correct order function.

    Args:
        client: Initialised BinanceFuturesClient.
        symbol: Trading pair (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        order_type: 'MARKET' or 'LIMIT'.
        quantity: Quantity to trade.
        price: Required for LIMIT orders; ignored for MARKET.

    Returns:
        Parsed order result dict.

    Raises:
        ValueError: If order_type is unsupported.
        Any exception raised by the client layer.
    """
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        if price is None:
            raise ValueError("price is required for LIMIT orders.")
        return place_limit_order(client, symbol, side, quantity, price)
    else:
        raise ValueError(f"Unsupported order type: {order_type}")
