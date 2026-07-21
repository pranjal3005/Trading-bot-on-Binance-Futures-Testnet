"""Small signed REST client for Binance USDT-M Futures Testnet."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from decimal import Decimal
from typing import Any
from urllib.parse import urlencode

import requests

BASE_URL = "https://testnet.binancefuture.com"


class BinanceAPIError(RuntimeError):
    """An error response returned by Binance."""

    def __init__(self, status_code: int, payload: Any):
        self.status_code = status_code
        self.payload = payload
        message = payload.get("msg", str(payload)) if isinstance(payload, dict) else str(payload)
        super().__init__(f"Binance API error ({status_code}): {message}")


class BinanceNetworkError(RuntimeError):
    """A timeout, connectivity, or malformed-response error."""


def _decimal_text(value: Decimal) -> str:
    return format(value, "f")


class BinanceFuturesClient:
    """Places signed order requests against Binance Futures Testnet only."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL, timeout: float = 15.0) -> None:
        if not api_key or not api_secret:
            raise ValueError("Binance API key and secret are required.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger("trading_bot.client")

    def _signed_params(self, params: dict[str, Any]) -> dict[str, Any]:
        signed = {**params, "timestamp": int(time.time() * 1000), "recvWindow": 5000}
        query = urlencode(signed)
        signed["signature"] = hmac.new(self.api_secret.encode(), query.encode(), hashlib.sha256).hexdigest()
        return signed

    def _request(self, method: str, path: str, params: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        signed = self._signed_params(params)
        safe_params = {key: value for key, value in signed.items() if key != "signature"}
        self.logger.info("API request | method=%s path=%s params=%s", method, path, safe_params)
        try:
            response = self.session.request(method, url, params=signed, headers={"X-MBX-APIKEY": self.api_key}, timeout=self.timeout)
        except requests.RequestException as exc:
            self.logger.exception("Network failure | method=%s path=%s error=%s", method, path, exc)
            raise BinanceNetworkError(f"Network failure calling Binance: {exc}") from exc
        try:
            payload = response.json()
        except ValueError as exc:
            self.logger.error("Invalid JSON response | status=%s body=%s", response.status_code, response.text)
            raise BinanceNetworkError("Binance returned a non-JSON response.") from exc
        self.logger.info("API response | status=%s payload=%s", response.status_code, payload)
        if not response.ok:
            self.logger.error("API error | status=%s payload=%s", response.status_code, payload)
            raise BinanceAPIError(response.status_code, payload)
        return payload

    def place_order(self, symbol: str, side: str, order_type: str, quantity: Decimal, price: Decimal | None = None) -> dict[str, Any]:
        """Submit a MARKET or LIMIT order and return Binance's response payload."""
        params: dict[str, Any] = {"symbol": symbol, "side": side, "type": order_type, "quantity": _decimal_text(quantity), "newOrderRespType": "RESULT"}
        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = _decimal_text(price) if price is not None else None
        return self._request("POST", "/fapi/v1/order", params)
