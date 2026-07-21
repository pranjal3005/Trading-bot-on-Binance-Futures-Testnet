"""Validation helpers for order input received from the CLI."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


class ValidationError(ValueError):
    """Raised when a requested order is malformed before reaching the API."""


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None


def _positive_decimal(value: str, field_name: str) -> Decimal:
    try:
        parsed = Decimal(value)
    except (InvalidOperation, TypeError) as exc:
        raise ValidationError(f"{field_name} must be a valid decimal number.") from exc
    if not parsed.is_finite() or parsed <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")
    return parsed


def validate_order(symbol: str, side: str, order_type: str, quantity: str, price: str | None) -> OrderRequest:
    """Normalize and validate generic USDT-M market or limit order values."""
    normalized_symbol = symbol.strip().upper()
    normalized_side = side.strip().upper()
    normalized_type = order_type.strip().upper()
    if not normalized_symbol or not normalized_symbol.isalnum():
        raise ValidationError("symbol must contain only letters and numbers, e.g. BTCUSDT.")
    if normalized_side not in {"BUY", "SELL"}:
        raise ValidationError("side must be BUY or SELL.")
    if normalized_type not in {"MARKET", "LIMIT"}:
        raise ValidationError("order type must be MARKET or LIMIT.")
    if normalized_type == "LIMIT" and price is None:
        raise ValidationError("price is required when order type is LIMIT.")
    if normalized_type == "MARKET" and price is not None:
        raise ValidationError("price is only accepted when order type is LIMIT.")
    return OrderRequest(normalized_symbol, normalized_side, normalized_type, _positive_decimal(quantity, "quantity"), _positive_decimal(price, "price") if price is not None else None)
