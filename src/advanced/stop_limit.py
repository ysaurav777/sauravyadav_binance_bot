"""
stop_limit.py
--------------
Hybrid Stop-Limit Order implementation for Binance Futures Testnet (USDT-M).

This script supports both:
 - ✅ Current Testnet endpoint: /fapi/v1/order
 - ✅ New Algo Service endpoint (effective Dec 2025): /fapi/v1/algoOrder

Usage:
    python src/advanced/stop_limit.py BTCUSDT SELL 0.001 100000 100500

Arguments:
    symbol      Trading pair (e.g., BTCUSDT)
    side        BUY or SELL
    qty         Quantity (float)
    price       Limit price (triggered order executes here)
    stopPrice   Trigger price (activates the limit order)
"""

import os
import sys
import argparse

# ✅ Allow imports from parent /src folder
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from common import send_signed_request, send_public_request, logger


def place_stop_limit(symbol, side, qty, price, stop_price, tif="GTC"):
    """Place a Stop-Limit order (Algo or legacy fallback)."""
    try:
        # --- Input validation ---
        if float(qty) <= 0 or float(price) <= 0 or float(stop_price) <= 0:
            raise ValueError("Quantity, price, and stopPrice must be positive numbers.")

        # --- Get current price for reference ---
        ticker = send_public_request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
        current_price = float(ticker["price"])
        logger.info(f"📊 Current {symbol} price: {current_price}")

        # --- Prevent invalid trigger prices ---
        if side.upper() == "BUY" and float(stop_price) <= current_price:
            msg = f"❌ Invalid BUY stop: stopPrice {stop_price} <= market {current_price}"
            logger.error(msg)
            print(msg)
            return None

        if side.upper() == "SELL" and float(stop_price) >= current_price:
            msg = f"❌ Invalid SELL stop: stopPrice {stop_price} >= market {current_price}"
            logger.error(msg)
            print(msg)
            return None

        # --- Construct payload ---
        payload = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": "STOP",
            "algoType": "STOP_LIMIT",     # For new Algo Service rollout
            "quantity": str(qty),
            "price": str(price),
            "stopPrice": str(stop_price),
            "timeInForce": tif,
            "workingType": "CONTRACT_PRICE"
        }

        logger.info(f"[SIGNED] Placing STOP-LIMIT {side.upper()} order: {payload}")

        # --- Try new Algo endpoint first ---
        try:
            resp = send_signed_request("POST", "/fapi/v1/algoOrder", payload)
            print("✅ Stop-Limit order placed via /fapi/v1/algoOrder")
            logger.info(f"✅ Stop-Limit order success (Algo) -> {resp}")
        except Exception as e:
            # --- Fallback for Testnet ---
            logger.warning(f"⚠️ AlgoOrder endpoint not supported ({e}). Falling back to /fapi/v1/order.")
            payload.pop("algoType", None)
            resp = send_signed_request("POST", "/fapi/v1/order", payload)
            print("✅ Stop-Limit order placed via /fapi/v1/order (fallback)")
            logger.info(f"✅ Stop-Limit order success (Fallback) -> {resp}")

        print(f"🧾 Response: {resp}")
        return resp

    except Exception as e:
        logger.exception("❌ Failed to place Stop-Limit order")
        print(f"❌ Error placing Stop-Limit order: {e}")
        return None


def main():
    parser = argparse.ArgumentParser(description="Place a Stop-Limit order on Binance Futures Testnet.")
    parser.add_argument("symbol", help="Trading symbol, e.g. BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("qty", type=float, help="Order quantity")
    parser.add_argument("price", type=float, help="Limit price (executed after trigger)")
    parser.add_argument("stop_price", type=float, help="Trigger price for activation")
    parser.add_argument("--tif", default="GTC", help="Time in force (default: GTC)")
    args = parser.parse_args()

    place_stop_limit(args.symbol, args.side, args.qty, args.price, args.stop_price, args.tif)


if __name__ == "__main__":
    main()
