"""Formatting utilities for order execution results."""

from typing import Any


def order_response_summary(response: dict[str, Any]) -> str:
    """Create human-readable output for normal Binance order responses."""
    return "\n".join([
        "Order response:",
        f"  orderId: {response.get('orderId', 'n/a')}",
        f"  status: {response.get('status', 'n/a')}",
        f"  executedQty: {response.get('executedQty', 'n/a')}",
        f"  avgPrice: {response.get('avgPrice', 'n/a')}",
    ])
