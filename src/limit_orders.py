"""
limit_orders.py
Place a limit order on USDT-M Futures testnet.
Usage:
  python src/limit_orders.py BTCUSDT SELL 0.001 60000.0 GTC
"""

import argparse
from common import send_signed_request, logger

ORDER_PATH = "/fapi/v1/order"
VALID_SIDES = {"BUY", "SELL"}


def validate_symbol(s):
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


def validate_price(p):
    p = float(p)
    if p <= 0:
        raise ValueError("Price must be > 0")
    return p


def place_limit_order(symbol: str, side: str, quantity: float, price: float, time_in_force: str = "GTC"):
    payload = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "timeInForce": time_in_force,
        "quantity": str(quantity),
        "price": str(price)
    }
    return send_signed_request("POST", ORDER_PATH, payload)


def main():
    parser = argparse.ArgumentParser(description="Place LIMIT order on Binance Futures Testnet (USDT-M)")
    parser.add_argument("symbol", type=str)
    parser.add_argument("side", type=str, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument("quantity", type=str)
    parser.add_argument("price", type=str)
    parser.add_argument("--tif", type=str, default="GTC", help="Time in Force (GTC/IOC/FOK)")

    args = parser.parse_args()

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        qty = validate_quantity(args.quantity)
        price = validate_price(args.price)
    except Exception as e:
        logger.error(f"Validation error: {e}")
        print("Input error:", e)
        return

    try:
        resp = place_limit_order(symbol, side, qty, price, args.tif)
        print("Order placed:", resp)
    except Exception as e:
        logger.exception("Failed to place limit order")
        print("Error:", e)


if __name__ == "__main__":
    main()
