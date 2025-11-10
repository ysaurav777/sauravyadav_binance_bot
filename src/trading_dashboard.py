"""
trading_dashboard.py
--------------------
Unified command-line interface for all trading operations:
Market, Limit, Stop-Limit, OCO, TWAP, and Position Status.

Usage:
    python src/trading_dashboard.py
"""

import os
import sys
import subprocess
import time

sys.path.append(os.path.dirname(__file__))
from common import logger


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def run_command(command):
    """Execute a Python command inside src/"""
    try:
        print(f"\n⚙️ Running: {command}")
        subprocess.run(command, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error executing command: {e}")


def menu():
    while True:
        clear_screen()
        print("""
================= 🧭 Binance Futures Bot Dashboard =================

1️⃣  Place Market Order
2️⃣  Place Limit Order
3️⃣  Place Stop-Limit Order
4️⃣  Place OCO Order
5️⃣  Execute TWAP Strategy
6️⃣  View Open Positions
7️⃣  Cancel All Open Orders
8️⃣  Exit

====================================================================
""")

        choice = input("👉 Enter choice (1-8): ").strip()

        if choice == "1":
            symbol = input("Symbol (e.g. BTCUSDT): ")
            side = input("BUY or SELL: ").upper()
            qty = input("Quantity (e.g. 0.001): ")
            run_command(f"python src/market_orders.py {symbol} {side} {qty}")

        elif choice == "2":
            symbol = input("Symbol: ")
            side = input("BUY or SELL: ").upper()
            qty = input("Quantity: ")
            price = input("Limit Price: ")
            tif = input("Time in Force (default GTC): ") or "GTC"
            run_command(f"python src/limit_orders.py {symbol} {side} {qty} {price} --tif {tif}")

        elif choice == "3":
            symbol = input("Symbol: ")
            side = input("BUY or SELL: ").upper()
            qty = input("Quantity: ")
            limit_price = input("Limit Price: ")
            stop_price = input("Stop Price: ")
            run_command(f"python src/advanced/stop_limit.py {symbol} {side} {qty} {limit_price} {stop_price}")

        elif choice == "4":
            symbol = input("Symbol: ")
            side = input("BUY or SELL: ").upper()
            qty = input("Quantity: ")
            tp = input("Take Profit price: ")
            sl = input("Stop Loss price: ")
            run_command(f"python src/advanced/oco.py {symbol} {side} {qty} {tp} {sl}")

        elif choice == "5":
            symbol = input("Symbol: ")
            side = input("BUY or SELL: ").upper()
            qty = input("Total Quantity: ")
            chunks = input("Number of chunks (default 5): ") or "5"
            interval = input("Interval (sec, default 5): ") or "5"
            run_command(f"python src/advanced/twap.py {symbol} {side} {qty} --chunks {chunks} --interval {interval}")

        elif choice == "6":
            symbol = input("Symbol (optional, Enter to skip): ")
            cmd = f"python src/manage/position_status.py {symbol}" if symbol else "python src/manage/position_status.py"
            run_command(cmd)

        elif choice == "7":
            symbol = input("Symbol (optional, Enter to skip): ")
            cmd = f"python src/manage/cancel_oco.py {symbol}" if symbol else "python src/manage/cancel_oco.py"
            run_command(cmd)

        elif choice == "8":
            print("👋 Exiting dashboard. Goodbye!")
            time.sleep(1)
            break
        else:
            print("❌ Invalid choice. Try again.")

        input("\nPress Enter to return to the menu...")


def main():
    try:
        menu()
    except KeyboardInterrupt:
        print("\n👋 Exiting. All processes stopped safely.")


if __name__ == "__main__":
    main()
