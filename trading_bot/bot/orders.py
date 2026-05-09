"""Order placement service."""

from __future__ import annotations

from typing import Any

from .client import BinanceFuturesClient


class OrderService:
    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    def build_order_payload(self, validated_order: dict[str, str]) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "symbol": validated_order["symbol"],
            "side": validated_order["side"],
            "type": validated_order["type"],
            "quantity": validated_order["quantity"],
        }

        if validated_order["type"] == "LIMIT":
            payload["price"] = validated_order["price"]
            payload["timeInForce"] = "GTC"

        return payload

    def place_order(self, validated_order: dict[str, str]) -> dict[str, Any]:
        payload = self.build_order_payload(validated_order)
        return self.client.place_order(payload)
