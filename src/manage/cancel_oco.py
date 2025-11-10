"""
cancel_oco.py
-------------
Cancels open Binance Futures orders (Stop, Take-Profit, OCO, etc.) for a given symbol.

Usage:
    python src/manage/cancel_oco.py BTCUSDT
"""

import os
import sys
import argparse
import time

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from common import send_signed_request, send_public_request, logger


def get_open_orders(symbol=None):
    """Fetch open orders (optionally filtered by symbol)"""
    params = {}
    if symbol:
        params["symbol"] = symbol.upper()
    resp = send_signed_request("GET", "/fapi/v1/openOrders", params)
    return resp


def cancel_order(symbol, order_id):
    """Cancel a single order"""
    payload = {"symbol": symbol.upper(), "orderId": order_id}
    resp = send_signed_request("DELETE", "/fapi/v1/order", payload)
    return resp


def cancel_all(symbol=None):
    """Cancel all open orders (or for a specific symbol)"""
    try:
        open_orders = get_open_orders(symbol)
        if not open_orders:
            print("✅ No open orders to cancel.")
            return

        print(f"🧾 Found {len(open_orders)} open orders to cancel...")
        for o in open_orders:
            order_id = o["orderId"]
            order_type = o["type"]
            side = o["side"]
            price = o.get("price", "0")
            stop_price = o.get("stopPrice", "0")
            logger.info(f"🗑️ Cancelling {order_type} {side} #{order_id} @ {price} stop={stop_price}")
            resp = cancel_order(o["symbol"], order_id)
            print(f"✅ Canceled {o['symbol']} {order_type} {side} -> ID {order_id}")
            time.sleep(0.3)
        print("🎯 All selected orders canceled successfully.")
    except Exception as e:
        logger.error(f"❌ Error while cancelling orders: {e}")
        print(f"❌ Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="Cancel open OCO/Stop/TP orders on Binance Futures Testnet.")
    parser.add_argument("symbol", nargs="?", help="Symbol to cancel orders for, e.g. BTCUSDT. Leave blank to cancel all.")
    args = parser.parse_args()

    symbol = args.symbol
    print("🔍 Checking open orders...")
    cancel_all(symbol)


if __name__ == "__main__":
    main()
