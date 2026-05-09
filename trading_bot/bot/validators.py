"""Input validation helpers for order placement."""

from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    if not symbol or not symbol.strip():
        raise ValidationError("symbol is required")

    normalized = symbol.strip().upper()
    if not normalized.endswith("USDT"):
        raise ValidationError("symbol must be a USDT-M pair, for example BTCUSDT")
    if not normalized.isalnum():
        raise ValidationError("symbol must contain only letters and numbers")
    return normalized


def normalize_side(side: str) -> str:
    normalized = side.strip().upper() if side else ""
    if normalized not in VALID_SIDES:
        raise ValidationError("side must be BUY or SELL")
    return normalized


def normalize_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper() if order_type else ""
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError("order type must be MARKET or LIMIT")
    return normalized


def positive_decimal(value: str, field_name: str) -> str:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid decimal number") from None

    if number <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")

    return format(number.normalize(), "f")


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, str]:
    normalized_type = normalize_order_type(order_type)

    validated = {
        "symbol": normalize_symbol(symbol),
        "side": normalize_side(side),
        "type": normalized_type,
        "quantity": positive_decimal(quantity, "quantity"),
    }

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders")
        validated["price"] = positive_decimal(price, "price")
    elif price is not None:
        raise ValidationError("price is only valid for LIMIT orders")

    return validated
