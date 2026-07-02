"""
Lightweight sanity tests (no pytest dependency needed — run directly with
`python tests_validators.py`). Covers the validation rules the assignment
explicitly asks for, plus the HMAC signing helper.
"""

from bot.client import FuturesTestnetClient
from bot.validators import ValidationError, build_order_request


def expect_ok(fn, *args, **kwargs):
    fn(*args, **kwargs)
    print(f"  PASS: {fn.__name__}{args}")


def expect_raises(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValidationError:
        print(f"  PASS (raised as expected): {args}")
        return
    raise AssertionError(f"Expected ValidationError for args={args}")


def test_validators():
    print("Validating good inputs...")
    build_order_request("BTCUSDT", "BUY", "MARKET", "0.01")
    build_order_request("ethusdt", "sell", "limit", "0.5", price="3000")
    build_order_request("BTCUSDT", "SELL", "STOP_MARKET", "0.01", stop_price="65000")
    print("  PASS: all valid inputs accepted")

    print("Validating bad inputs...")
    expect_raises(build_order_request, "BT", "BUY", "MARKET", "0.01")           # bad symbol
    expect_raises(build_order_request, "BTCUSDT", "HOLD", "MARKET", "0.01")     # bad side
    expect_raises(build_order_request, "BTCUSDT", "BUY", "STOPLOSS", "0.01")    # bad type
    expect_raises(build_order_request, "BTCUSDT", "BUY", "MARKET", "-5")        # bad qty
    expect_raises(build_order_request, "BTCUSDT", "BUY", "LIMIT", "0.01")       # missing price
    expect_raises(build_order_request, "BTCUSDT", "BUY", "STOP_MARKET", "0.01")  # missing stop_price


def test_signing():
    print("Validating HMAC signing...")
    client = FuturesTestnetClient(api_key="k", api_secret="s")
    signed = client._sign({"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 0.01})
    assert "signature" in signed and len(signed["signature"]) == 64
    assert "timestamp" in signed and "recvWindow" in signed
    print("  PASS: signature present and well-formed")


if __name__ == "__main__":
    test_validators()
    test_signing()
    print("\nAll tests passed.")
