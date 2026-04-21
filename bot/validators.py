"""
Input validation for CLI parameters.
All validators raise ValueError with clear messages on bad input.
"""

import re
from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}

# Binance symbol pattern: 2-10 uppercase letters
_SYMBOL_RE = re.compile(r"^[A-Z]{2,20}$")


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalise a trading symbol.

    Args:
        symbol: Raw symbol string (e.g. 'btcusdt' or 'BTCUSDT').

    Returns:
        Upper-cased symbol string.

    Raises:
        ValueError: If the symbol format is invalid.
    """
    normalised = symbol.strip().upper()
    if not _SYMBOL_RE.match(normalised):
        raise ValueError(
            f"Invalid symbol '{symbol}'. "
            "Expected 2-20 uppercase letters, e.g. BTCUSDT."
        )
    return normalised


def validate_side(side: str) -> str:
    """
    Validate order side.

    Args:
        side: 'BUY' or 'SELL' (case-insensitive).

    Returns:
        Upper-cased side string.

    Raises:
        ValueError: If side is not BUY or SELL.
    """
    normalised = side.strip().upper()
    if normalised not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return normalised


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Args:
        order_type: 'MARKET' or 'LIMIT' (case-insensitive).

    Returns:
        Upper-cased order type string.

    Raises:
        ValueError: If order type is not supported.
    """
    normalised = order_type.strip().upper()
    if normalised not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return normalised


def validate_quantity(quantity: float) -> float:
    """
    Validate order quantity.

    Args:
        quantity: Numeric quantity to trade.

    Returns:
        The validated quantity as a float.

    Raises:
        ValueError: If quantity is not positive.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Invalid quantity '{quantity}'. Must be a positive number.") from exc

    if qty <= 0:
        raise ValueError(
            f"Quantity must be greater than 0. Got: {quantity}."
        )
    return qty


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate the price field.

    For LIMIT orders the price is required and must be positive.
    For MARKET orders it must be absent (or None).

    Args:
        price: Numeric price or None.
        order_type: Normalised order type ('MARKET' or 'LIMIT').

    Returns:
        The validated price (float) or None for MARKET orders.

    Raises:
        ValueError: If the price constraint is violated.
    """
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        try:
            p = float(price)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"Invalid price '{price}'. Must be a positive number.") from exc
        if p <= 0:
            raise ValueError(f"Price must be greater than 0. Got: {price}.")
        return p

    # MARKET order — price should not be supplied
    if price is not None:
        raise ValueError(
            "Price must not be specified for MARKET orders. "
            "Remove the --price argument."
        )
    return None


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """
    Run all validations and return a dict of normalised values.

    Args:
        symbol: Trading pair symbol.
        side: BUY or SELL.
        order_type: MARKET or LIMIT.
        quantity: Amount to trade.
        price: Limit price (required for LIMIT orders).

    Returns:
        Dictionary with keys: symbol, side, order_type, quantity, price.

    Raises:
        ValueError: On any validation failure.
    """
    norm_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": norm_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, norm_type),
    }
