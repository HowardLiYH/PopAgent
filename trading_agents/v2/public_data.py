"""Bounded public acquisition boundary, separate from offline strategy execution.

Explicit venue permission, fixed HTTPS origin, GET whitelist, no credentials,
redirects, order routes or arbitrary URL input. This is not a general HTTP client.
"""

import hashlib
import json
import ssl
import time
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, HTTPSHandler, build_opener
from .contracts import Contract


class PublicReadPermission(Contract):
    binance_allowed: bool = False


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise PermissionError("public data redirects forbidden")


class PublicDataClient:
    ORIGIN = "https://fapi.binance.com"
    ALLOWED = {
        "/fapi/v1/time": frozenset(),
        "/fapi/v1/fundingRate": frozenset(("symbol", "startTime", "endTime", "limit")),
        "/fapi/v1/markPriceKlines": frozenset(
            ("symbol", "interval", "startTime", "endTime", "limit")
        ),
        "/fapi/v1/klines": frozenset(
            ("symbol", "interval", "startTime", "endTime", "limit")
        ),
        "/fapi/v1/premiumIndex": frozenset(("symbol",)),
        "/fapi/v1/ticker/bookTicker": frozenset(("symbol",)),
    }

    def __init__(self, permission, request_budget=12, cafile=None, opener=None):
        self.permission = PublicReadPermission.model_validate(permission)
        if type(request_budget) is not int or not 1 <= request_budget <= 100:
            raise ValueError("bounded request budget required")
        self.remaining = request_budget
        self.opener = (
            opener
            if opener is not None
            else build_opener(
                HTTPSHandler(context=ssl.create_default_context(cafile=cafile)),
                NoRedirect,
            )
        )

    def get(self, endpoint, **params):
        if not self.permission.binance_allowed:
            raise PermissionError("Binance permission not granted")
        if endpoint not in self.ALLOWED or set(params) != set(self.ALLOWED[endpoint]):
            raise PermissionError("unapproved public endpoint/parameters")
        if "symbol" in params and params["symbol"] not in (
            "BTCUSDT",
            "ETHUSDT",
            "SOLUSDT",
        ):
            raise ValueError("unapproved instrument")
        if "interval" in params and params["interval"] not in ("1m", "1h", "4h"):
            raise ValueError("unsupported interval")
        for key in ("startTime", "endTime", "limit"):
            if key in params and (type(params[key]) is not int or params[key] < 0):
                raise ValueError("integer time/limit required")
        if "limit" in params and not 1 <= params["limit"] <= 1000:
            raise ValueError("limit outside cap")
        if "startTime" in params and (
            params["startTime"] >= params["endTime"]
            or params["endTime"] - params["startTime"] > 32 * 86400000
        ):
            raise ValueError("time window must be positive and at most 32 days")
        if self.remaining <= 0:
            raise PermissionError("public request budget exhausted")
        self.remaining -= 1
        url = self.ORIGIN + endpoint + ("?" + urlencode(params) if params else "")
        requested = time.time_ns() // 1000000
        with self.opener.open(url, timeout=20) as response:
            if response.status != 200:
                raise ValueError("unexpected HTTP status")
            raw = response.read(5000001)
        if len(raw) > 5000000:
            raise ValueError("response byte budget exceeded")
        received = time.time_ns() // 1000000
        return {
            "endpoint": endpoint,
            "parameters": params,
            "requested_ms": requested,
            "received_ms": received,
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "response": json.loads(raw),
        }
