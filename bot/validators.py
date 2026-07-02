"""
Input validation for the trading bot CLI.

Keeping this separate from the CLI layer and the API client makes each
piece independently testable and keeps error messages consistent.
"""

import re
from dataclasses import dataclass
from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}  # STOP_MARKET = bonus order type

# Binance Futures symbols are uppercase alphanumeric, e.g. BTCUSDT, ETHUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


class ValidationError(Exception):
    """Raised when user-supplied CLI input fails validation."""


@dataclass
class OrderRequest:
    """A validated, ready-to-send order request."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None


def validate_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected an uppercase trading pair "
            f"like BTCUSDT or ETHUSDT."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity '{quantity}' is not a valid number.")
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0.")
    return quantity


def validate_price(price, field_name: str = "price") -> float:
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name.capitalize()} '{price}' is not a valid number.")
    if price <= 0:
        raise ValidationError(f"{field_name.capitalize()} must be greater than 0.")
    return price


def build_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
    stop_price=None,
) -> OrderRequest:
    """Validate all raw CLI args and return a clean OrderRequest.

    Raises ValidationError with a clear, user-facing message on the first
    problem encountered.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)

    parsed_price = None
    parsed_stop_price = None

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        parsed_price = validate_price(price, "price")

    if order_type == "STOP_MARKET":
        if stop_price is None:
            raise ValidationError("stop_price is required for STOP_MARKET orders.")
        parsed_stop_price = validate_price(stop_price, "stop_price")

    if order_type == "MARKET" and price is not None:
        # Not an error, just ignored -- flag it so the user isn't confused
        # about why the price they passed had no effect.
        pass

    return OrderRequest(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=parsed_price,
        stop_price=parsed_stop_price,
    )
