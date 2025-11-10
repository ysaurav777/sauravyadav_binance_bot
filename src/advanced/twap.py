"""
twap.py
-------
Time-Weighted Average Price (TWAP) order execution strategy for Binance Futures Testnet.

Usage:
    python src/advanced/twap.py BTCUSDT BUY 0.01 --chunks 10 --interval 5
"""

import os
import sys
import time
import argparse

# Add root path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from common import send_signed_request, send_public_request, logger


def get_market_price(symbol):
    """Fetch latest market price"""
    resp = send_public_request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
    return float(resp["price"])


def place_market_order(symbol, side, qty):
    """Place a single market order"""
    payload = {
        "symbol": symbol.upper(),
        "side": side.upper(),
        "type": "MARKET",
        "quantity": str(qty),
    }
    logger.info(f"📈 Executing {side} market order for {qty} {symbol}")
    resp = send_signed_request("POST", "/fapi/v1/order", payload)
    return resp


def twap(symbol, side, total_qty, chunks, interval):
    """Execute TWAP order splitting"""
    symbol = symbol.upper()
    side = side.upper()
    qty_per_order = round(total_qty / chunks, 6)

    print(f"⚙️ TWAP Strategy: {side} {total_qty} {symbol} in {chunks} chunks every {interval}s")
    logger.info(f"Starting TWAP: {symbol} {side} {total_qty} ({chunks} chunks @ {interval}s each)")

    for i in range(1, chunks + 1):
        try:
            current_price = get_market_price(symbol)
            print(f"📊 [{i}/{chunks}] Current {symbol} price: {current_price:.2f}")
            resp = place_market_order(symbol, side, qty_per_order)
            avg_price = resp.get("avgPrice", "N/A")
            print(f"✅ Order {i}/{chunks} placed @ {avg_price}")
            logger.info(f"✅ TWAP order {i}/{chunks} success -> {resp}")
        except Exception as e:
            logger.error(f"❌ Error in TWAP order {i}/{chunks}: {e}")
            print(f"❌ Error placing order {i}/{chunks}: {e}")

        if i < chunks:
            time.sleep(interval)

    print(f"🎯 TWAP execution complete ({chunks} orders placed).")
    logger.info("🎯 TWAP strategy complete.")


def main():
    parser = argparse.ArgumentParser(description="Execute TWAP strategy on Binance Futures Testnet.")
    parser.add_argument("symbol", help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("qty", type=float, help="Total quantity to execute")
    parser.add_argument("--chunks", type=int, default=5, help="Number of orders (default 5)")
    parser.add_argument("--interval", type=int, default=5, help="Seconds between each order (default 5)")
    args = parser.parse_args()

    # ✅ Make sure twap() is defined above before calling
    twap(args.symbol, args.side, args.qty, args.chunks, args.interval)


if __name__ == "__main__":
    main()
