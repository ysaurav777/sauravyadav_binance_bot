# 🧭 Binance Futures Trading Bot (Testnet)

### Developer: **Saurav Yadav**
A Python-based automated trading bot for **Binance USDT-M Futures Testnet**, built with modular structure and CLI control.  
It supports **Market**, **Limit**, **Stop-Limit**, **OCO**, and **TWAP** orders — with live logging, error handling, and testnet integration.

---

## 📁 Project Structure

SauravYadav_binance_bot/
│
├── bot.log # Detailed logs for all API actions
├── README.md # Documentation and setup instructions
│
├── /src/ # Core source code
│ ├── common.py # Shared utilities (signing, requests, logging)
│ ├── test_connection.py # Initial connection validation
│ ├── test_endpoints.py # Endpoint verification
│ │
│ ├── market_orders.py # Market order logic
│ ├── limit_orders.py # Limit order logic
│ │
│ ├── /advanced/ # Advanced order strategies
│ │ ├── stop_limit.py # Stop-Limit order implementation
│ │ ├── oco.py # OCO (One-Cancels-the-Other) order logic
│ │ ├── twap.py # TWAP (Time-Weighted Average Price) strategy
│ │
│ ├── /manage/ # Position & order management
│ │ ├── cancel_oco.py # Cancel OCO or all open orders
│ │ └── position_status.py # Show open positions and balances
│ │
│ └── trading_dashboard.py # Unified CLI-based trading control center
│
└── report.pdf # Optional: Screenshots & analysis

yaml
Copy code

---

## ⚙️ Installation & Setup

### 1️⃣ Clone or unzip the project

```bash
git clone https://github.com/<your_username>/SauravYadav_binance_bot.git
cd SauravYadav_binance_bot
2️⃣ Create a Python virtual environment
bash
Copy code
python -m venv venv
venv\Scripts\activate   # Windows
# or
source venv/bin/activate   # macOS/Linux
3️⃣ Install dependencies
bash
Copy code
pip install requests python-binance python-dotenv
🔑 Environment Variables
Create a .env file in the project root with:

bash
Copy code
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_secret_key
BINANCE_BASE_URL=https://testnet.binancefuture.com
⚠️ Use Testnet credentials from Binance Demo Futures.
The bot is NOT for real trading and only connects to the USDT-M Futures Testnet.

🧪 Testing Your Connection
Run the test connection script first:

bash
Copy code
python src/test_connection.py
If you see ✅ messages like below, your keys and network setup are correct:

yaml
Copy code
✅ Ping: OK
✅ Server Time: OK
✅ Account Info: OK
✅ Balance: OK
💹 Basic Usage
🟢 Market Order
bash
Copy code
python src/market_orders.py BTCUSDT BUY 0.001
🔵 Limit Order
bash
Copy code
python src/limit_orders.py BTCUSDT SELL 0.001 102000
🟠 Stop-Limit Order
bash
Copy code
python src/advanced/stop_limit.py BTCUSDT SELL 0.001 100000 100500
🔴 OCO Order (Take-Profit + Stop-Loss)
bash
Copy code
python src/advanced/oco.py BTCUSDT SELL 0.001 108000 104000
🕒 TWAP Order (split over time)
bash
Copy code
python src/advanced/twap.py BTCUSDT BUY 0.01 --chunks 5 --interval 5
🧭 Unified Dashboard (Recommended)
Launch the interactive control center:

bash
Copy code
python src/trading_dashboard.py
You’ll see:

pgsql
Copy code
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
Then you can interactively execute trading actions and view positions.

📜 Logging
All activity is logged to bot.log, including:

Request and response details

Order IDs and status updates

Error messages (HTTP/Validation)

Execution timestamps
.


📈 Future Enhancements (Planned)

 Add Grid Trading Strategy

 Add real-time WebSocket PnL updates

 Integrate Fear & Greed Index API for sentiment-aware trading

 Build lightweight Streamlit Web Dashboard

🧠 Reference Docs

Binance Futures API: https://binance-docs.github.io/apidocs/futures/en/

Binance Testnet: https://testnet.binancefuture.com

Python-Binance Library: https://python-binance.readthedocs.io/

🏁 Example Session Summary
✅ Ping: OK
✅ Balance: 5000 USDT
✅ Market BUY 0.001 BTCUSDT
✅ Limit SELL 0.001 @ 102000
✅ Stop-Limit SELL placed (Stop: 100500, Limit: 100000)
✅ TWAP BUY executed in 5 chunks
✅ All positions cancelled

👨‍💻 Author

Saurav Yadav
Python Developer | Algorithmic Trading Enthusiast
📧 ysaurav777@gamil.com

🌐 https://github.com/ysaurav777
