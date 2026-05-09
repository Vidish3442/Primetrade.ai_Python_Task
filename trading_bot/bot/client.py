"""Small Binance Futures Testnet REST client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    import requests
except ImportError:
    requests = None

from .exceptions import BinanceAPIError, ConfigurationError

LOGGER = logging.getLogger(__name__)
DEFAULT_BASE_URL = "https://testnet.binancefuture.com"


class BinanceFuturesClient:
    """Wrapper for signed Binance USDT-M Futures REST API requests."""

    def __init__(
        self,
        api_key: str | None,
        api_secret: str | None,
        base_url: str = DEFAULT_BASE_URL,
        timeout: int = 10,
        recv_window: int = 5000,
    ) -> None:
        if not api_key:
            raise ConfigurationError("BINANCE_API_KEY is required")
        if not api_secret:
            raise ConfigurationError("BINANCE_API_SECRET is required")

        self.api_key = api_key
        self.api_secret = api_secret.encode("utf-8")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.recv_window = recv_window
        self.session = requests.Session() if requests else None
        if self.session:
            self.session.headers.update({"X-MBX-APIKEY": api_key})

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret,
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        request_params = dict(params or {})
        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = self.recv_window
            request_params["signature"] = self._sign(request_params)

        url = f"{self.base_url}{path}"
        safe_params = {
            key: ("***" if key == "signature" else value)
            for key, value in request_params.items()
        }
        LOGGER.info(
            "api_request method=%s url=%s params=%s",
            method.upper(),
            url,
            safe_params,
        )

        if self.session:
            status_code, payload, raw_text = self._request_with_requests(
                method,
                url,
                request_params,
            )
        else:
            status_code, payload, raw_text = self._request_with_urllib(
                method,
                url,
                request_params,
            )

        LOGGER.info("api_response status_code=%s payload=%s", status_code, payload)

        if status_code >= 400:
            message = payload.get("msg", raw_text)
            code = payload.get("code", status_code)
            raise BinanceAPIError(f"Binance API error {code}: {message}")

        return payload

    def _request_with_requests(
        self,
        method: str,
        url: str,
        params: dict[str, Any],
    ) -> tuple[int, dict[str, Any], str]:
        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            LOGGER.exception("network_error method=%s url=%s", method.upper(), url)
            raise BinanceAPIError(f"Network error while calling Binance: {exc}") from exc

        try:
            payload = response.json()
        except ValueError:
            payload = {"raw": response.text}

        return response.status_code, payload, response.text

    def _request_with_urllib(
        self,
        method: str,
        url: str,
        params: dict[str, Any],
    ) -> tuple[int, dict[str, Any], str]:
        import json

        full_url = f"{url}?{urlencode(params, doseq=True)}"
        request = Request(
            full_url,
            method=method.upper(),
            headers={"X-MBX-APIKEY": self.api_key},
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw_text = response.read().decode("utf-8")
                status_code = response.status
        except HTTPError as exc:
            raw_text = exc.read().decode("utf-8")
            status_code = exc.code
        except URLError as exc:
            LOGGER.exception("network_error method=%s url=%s", method.upper(), url)
            raise BinanceAPIError(f"Network error while calling Binance: {exc}") from exc

        try:
            payload = json.loads(raw_text)
        except ValueError:
            payload = {"raw": raw_text}

        return status_code, payload, raw_text

    def place_order(self, order_params: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", order_params, signed=True)
