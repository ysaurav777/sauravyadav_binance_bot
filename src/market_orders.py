"""
market_orders.py
Place a market order on USDT-M Futures testnet.
Usage:
  python src/market_orders.py BTCUSDT BUY 0.001
"""

import argparse
from common import send_signed_request, logger

ORDER_PATH = "/fapi/v1/order"  # USDT-M futures new order endpoint

VALID_SIDES = {"BUY", "SELL"}


def validate_symbol(s):
    # Minimal validation: symbol must be uppercase alphanumeric and end with USDT (you can expand)
    if not s.isalnum():
        raise ValueError("Symbol looks invalid")
    return s.upper()


def validate_side(s):
    s = s.upper()
    if s not in VALID_SIDES:
        raise ValueError("Side must be BUY or SELL")
    return s


def validate_quantity(q):
    q = float(q)
    if q <= 0:
        raise ValueError("Quantity must be > 0")
    return q


def place_market_order(symbol: str, side: str, quantity: float, reduce_only: bool = False):
    payload = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": str(quantity),
        "reduceOnly": str(reduce_only).lower()  # 'true'/'false'
    }
    return send_signed_request("POST", ORDER_PATH, payload)


def main():
    parser = argparse.ArgumentParser(description="Place market order on Binance Futures Testnet (USDT-M)")
    parser.add_argument("symbol", type=str)
    parser.add_argument("side", type=str, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument("quantity", type=str)
    args = parser.parse_args()

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        qty = validate_quantity(args.quantity)
    except Exception as e:
        logger.error(f"Validation error: {e}")
        print("Input error:", e)
        return

    try:
        resp = place_market_order(symbol, side, qty)
        print("Order placed:", resp)
    except Exception as e:
        logger.exception("Failed to place market order")
        print("Error:", e)


if __name__ == "__main__":
    main()
