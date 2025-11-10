"""
test_endpoints.py
Quick sanity test for Binance USDT-M Futures Testnet connectivity.
"""

from common import send_signed_request, send_public_request, logger

def test_endpoint(name, method, path, signed=False):
    try:
        if signed:
            resp = send_signed_request(method, path, {})
        else:
            resp = send_public_request(method, path)
        print(f"✅ {name}: OK")
        logger.info(f"{name} success -> {resp}")
    except Exception as e:
        print(f"❌ {name}: {e}")
        logger.exception(f"{name} failed")

def main():
    print("🔍 Testing Binance Futures Testnet endpoints...\n")

    # Public
    test_endpoint("Ping", "GET", "/fapi/v1/ping")
    test_endpoint("Server Time", "GET", "/fapi/v1/time")

    # Signed (requires valid Futures Testnet keys)
    test_endpoint("Account Info", "GET", "/fapi/v2/account", signed=True)
    test_endpoint("Position Risk", "GET", "/fapi/v2/positionRisk", signed=True)
    test_endpoint("Balance", "GET", "/fapi/v2/balance", signed=True)

    print("\n✅ Test completed — check bot.log for detailed responses.\n")

if __name__ == "__main__":
    main()
