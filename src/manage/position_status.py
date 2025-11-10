"""
position_status.py
------------------
Displays open Binance Futures positions with size, entry price, and unrealized PnL.

Usage:
    python src/manage/position_status.py
"""

import os
import sys
import argparse

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from common import send_signed_request, logger


def get_positions(symbol=None):
    """Fetch all positions (optionally filtered by symbol)"""
    params = {}
    if symbol:
        params["symbol"] = symbol.upper()
    resp = send_signed_request("GET", "/fapi/v2/positionRisk", params)
    return resp


def display_positions(symbol=None):
    """Display formatted open positions"""
    try:
        positions = get_positions(symbol)
        open_positions = [p for p in positions if float(p["positionAmt"]) != 0.0]

        if not open_positions:
            print("✅ No open positions found.")
            return

        print(f"\n📊 Open Futures Positions {'for ' + symbol if symbol else ''}")
        print("-" * 70)
        for pos in open_positions:
            sym = pos["symbol"]
            amt = float(pos["positionAmt"])
            entry = float(pos["entryPrice"])
            pnl = float(pos["unRealizedProfit"])
            side = "LONG" if amt > 0 else "SHORT"
            print(f"{sym:<10} | {side:<6} {abs(amt):<10} @ {entry:<12} | Unrealized PnL: {pnl:.2f} USDT")
        print("-" * 70)
    except Exception as e:
        logger.error(f"❌ Error fetching position data: {e}")
        print(f"❌ Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="Show open Binance Futures positions (Testnet).")
    parser.add_argument("symbol", nargs="?", help="Symbol, e.g. BTCUSDT (optional)")
    args = parser.parse_args()

    display_positions(args.symbol)


if __name__ == "__main__":
    main()
