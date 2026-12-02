import gzip
import io
import time
import pytest
from tools.v2.sample_mr_quote import read_body, inspect_gzip, NoRedirect


class Response(io.BytesIO):
    def __init__(self, body, length=None):
        super().__init__(body)
        self.headers = {} if length is None else {"Content-Length": str(length)}


def test_mr_quote_caps_before_and_during_body(tmp_path):
    response = Response(b"abcdef", 6)
    result = read_body(
        response, tmp_path / "declared", cap=5, deadline=time.monotonic() + 1
    )
    assert result["received_bytes"] == 0 and response.tell() == 0
    assert not (tmp_path / "declared").exists()
    response = Response(b"abcdef")
    result = read_body(
        response, tmp_path / "unknown", cap=5, deadline=time.monotonic() + 1
    )
    assert result["status"].startswith("partial")
    assert (tmp_path / "unknown").read_bytes() == b"abcde"
    assert (
        NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.com")
        is None
    )


def test_mr_quote_quality_and_decompression_limit(tmp_path):
    path = tmp_path / "q.gz"
    text = "exchange,symbol,timestamp,local_timestamp,ask_amount,ask_price,bid_price,bid_amount\n"
    for ask, bid in [(101, 100), (99, 100), ("", 100)]:
        text += f"binance-futures,BTCUSDT,1735689600000000,1735689600000100,1,{ask},{bid},1\n"
    path.write_bytes(gzip.compress(text.encode()))
    result = inspect_gzip(path, deadline=time.monotonic() + 1)
    assert (
        result["rows"],
        result["valid_two_sided"],
        result["crossed"],
        result["missing_sides"],
    ) == (3, 1, 1, 1)
    with pytest.raises(BufferError):
        inspect_gzip(path, cap=100, deadline=time.monotonic() + 1)
