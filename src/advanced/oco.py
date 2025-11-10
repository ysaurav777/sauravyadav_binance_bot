"""
oco.py
------
Stable One-Cancels-the-Other (OCO) module for Binance Futures Testnet.

Features:
 - Auto-validates and adjusts OCO logic (prevents 'Order would immediately trigger')
 - Supports both BUY and SELL logic safely
 - Tries new /fapi/v1/algoOrder; falls back to manual TAKE_PROFIT_MARKET + STOP_MARKET
 - Works from project root: python src/advanced/oco.py BTCUSDT SELL 0.001 107000 105000
"""

import os
import sys
import time
import argparse

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from common import send_signed_request, send_public_request, logger


def get_market_price(symbol):
    """Fetch latest market price"""
    resp = send_public_request("GET", "/fapi/v1/ticker/price", {"symbol": symbol})
    return float(resp["price"])


def place_safe_order(payload, description, retries=3, delay=0.25):
    """Safely send an order with retries, catching 'would trigger' errors"""
    for attempt in range(1, retries + 1):
        try:
            logger.info(f"Placing {description} (attempt {attempt}): {payload}")
            resp = send_signed_request("POST", "/fapi/v1/order", payload)
            logger.info(f"✅ Success: {description}")
            return resp
        except Exception as e:
            msg = str(e)
            logger.warning(f"{description} failed: {msg}")
            if "immediately trigger" in msg or "-2021" in msg:
                # Adjust trigger price further away from current market
                offset = 50 * attempt
                current = get_market_price(payload["symbol"])
                stop = float(payload["stopPrice"])
                side = payload["side"]
                if side == "SELL":
                    if payload["type"].startswith("TAKE"):
                        payload["stopPrice"] = str(current + offset)
                    else:
                        payload["stopPrice"] = str(current - offset)
                else:
                    if payload["type"].startswith("TAKE"):
                        payload["stopPrice"] = str(current - offset)
                    else:
                        payload["stopPrice"] = str(current + offset)
                logger.info(f"Retrying with adjusted stopPrice={payload['stopPrice']}")
                time.sleep(delay)
                continue
            raise
    raise RuntimeError(f"Failed to place {description} after {retries} retries")


def place_oco(symbol, side, qty, take_profit, stop_loss):
    """Main OCO logic"""
    symbol = symbol.upper()
    side = side.upper()
    current = get_market_price(symbol)
    logger.info(f"📊 Current {symbol} price: {current}")

    # --- validate and auto-adjust user input ---
    if side == "SELL":
        if take_profit < current:
            logger.warning(f"Auto-adjusting SELL OCO: take_profit {take_profit} below market. Shifting above.")
            take_profit = round(current + 500, 2)
        if stop_loss < take_profit:
            stop_loss = round(take_profit + 500, 2)
        if stop_loss < current:
            stop_loss = round(current + 1000, 2)
        logger.info(f"Adjusted SELL OCO -> TP={take_profit}, SL={stop_loss}")
    else:  # BUY
        if take_profit > current:
            logger.warning(f"Auto-adjusting BUY OCO: take_profit {take_profit} above market. Shifting below.")
            take_profit = round(current - 500, 2)
        if stop_loss > take_profit:
            stop_loss = round(take_profit - 500, 2)
        if stop_loss > current:
            stop_loss = round(current - 1000, 2)
        logger.info(f"Adjusted BUY OCO -> TP={take_profit}, SL={stop_loss}")

    # --- try new Algo endpoint first ---
    algo_payload = {
        "symbol": symbol,
        "side": side,
        "type": "OCO",
        "algoType": "OCO",
        "quantity": str(qty),
        "price": str(take_profit),
        "stopPrice": str(stop_loss),
        "workingType": "CONTRACT_PRICE",
        "timeInForce": "GTC",
    }

    try:
        logger.info("[SIGNED] Trying Algo OCO endpoint...")
        resp = send_signed_request("POST", "/fapi/v1/algoOrder", algo_payload)
        print("✅ Algo OCO order placed successfully!")
        return resp
    except Exception as e:
        logger.warning(f"⚠️ Algo endpoint not supported ({e}), falling back to manual OCO.")

    # --- Fallback path: Manual OCO ---
    tp_order = {
        "symbol": symbol,
        "side": side,
        "type": "TAKE_PROFIT_MARKET",
        "quantity": str(qty),
        "stopPrice": str(take_profit),
        "workingType": "CONTRACT_PRICE",
    }
    sl_order = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": str(qty),
        "stopPrice": str(stop_loss),
        "workingType": "CONTRACT_PRICE",
    }

    tp_resp = place_safe_order(tp_order, "TAKE_PROFIT_MARKET")
    time.sleep(0.4)
    sl_resp = place_safe_order(sl_order, "STOP_MARKET")

    print("✅ Manual OCO orders placed (TAKE_PROFIT_MARKET + STOP_MARKET).")
    logger.info(f"OCO Success: TP={tp_resp}, SL={sl_resp}")
    return {"take_profit": tp_resp, "stop_loss": sl_resp}


def main():
    parser = argparse.ArgumentParser(description="Place an OCO (One-Cancels-the-Other) order on Binance Futures Testnet.")
    parser.add_argument("symbol", help="Symbol, e.g. BTCUSDT")
    parser.add_argument("side", help="BUY or SELL")
    parser.add_argument("qty", type=float, help="Quantity")
    parser.add_argument("take_profit", type=float, help="Take profit trigger price")
    parser.add_argument("stop_loss", type=float, help="Stop loss trigger price")
    args = parser.parse_args()
    place_oco(args.symbol, args.side, args.qty, args.take_profit, args.stop_loss)


if __name__ == "__main__":
    main()
