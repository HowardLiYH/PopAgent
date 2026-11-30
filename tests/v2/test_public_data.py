import io
import pytest
from trading_agents.v2.public_data import PublicDataClient, PublicReadPermission


class Response(io.BytesIO):
    status = 200


class Fake:
    def __init__(self):
        self.calls = []

    def open(self, url, timeout):
        self.calls.append((url, timeout))
        return Response(b'{"serverTime":1}')


def test_public_permission_routes_and_budget():
    fake = Fake()
    client = PublicDataClient(PublicReadPermission(), opener=fake)
    with pytest.raises(PermissionError):
        client.get("/fapi/v1/time")
    assert not fake.calls
    client = PublicDataClient(
        PublicReadPermission(binance_allowed=True), request_budget=1, opener=fake
    )
    for path, params in [
        ("/fapi/v1/order", {}),
        ("/fapi/v1/time", {"signature": "x"}),
        ("https://evil.example", {}),
    ]:
        with pytest.raises(PermissionError):
            client.get(path, **params)
    assert client.get("/fapi/v1/time")["response"]["serverTime"] == 1
    assert fake.calls[0][0] == "https://fapi.binance.com/fapi/v1/time"
    with pytest.raises(PermissionError):
        client.get("/fapi/v1/time")


def test_invalid_public_query_does_not_send():
    fake = Fake()
    client = PublicDataClient(PublicReadPermission(binance_allowed=True), opener=fake)
    with pytest.raises(ValueError):
        client.get(
            "/fapi/v1/fundingRate",
            symbol="BTCUSDT",
            startTime=0,
            endTime=33 * 86400000,
            limit=100,
        )
    with pytest.raises(ValueError):
        client.get("/fapi/v1/premiumIndex", symbol="BTCUSDT&signature=x")
    assert not fake.calls


def test_monthly_acquisition_boundaries_and_duplicate_rejection():
    from tools.v2.download_funding import windows, validate

    months = windows()
    assert (
        len(months) == 22 and months[0][0] == "2025-01" and months[-1][0] == "2026-10"
    )
    assert all(a[2] + 1 == b[1] for a, b in zip(months, months[1:]))
    assert all(end - start < 32 * 86400000 for _, start, end in months)
    _, start, end = months[0]
    receipt = {
        "endpoint": "/fapi/v1/fundingRate",
        "parameters": {
            "symbol": "BTCUSDT",
            "startTime": start,
            "endTime": end,
            "limit": 1000,
        },
        "response": [
            {
                "symbol": "BTCUSDT",
                "fundingTime": start + 7,
                "fundingRate": "0.0001",
                "markPrice": "100000",
            }
        ],
    }
    assert len(validate(receipt, "BTCUSDT", start, end)) == 1
    receipt["response"] *= 2
    with pytest.raises(ValueError, match="unique"):
        validate(receipt, "BTCUSDT", start, end)
