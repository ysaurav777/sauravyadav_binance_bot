"""
common.py
----------------------------------------
Binance Futures USDT-M Testnet utilities.
Updated for Algo Order migration (effective Dec 2, 2025).

Supports:
  - Standard orders: /fapi/v1/order
  - Algo orders: /fapi/v1/algoOrder, /fapi/v1/openAlgoOrders, etc.
"""

import time
import logging
import hmac
import hashlib
import requests
import urllib.parse
from dotenv import load_dotenv
import os

# === Load environment ===
load_dotenv()
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")
BASE_URL = os.getenv("BINANCE_BASE_URL", "https://demo-fapi.binance.com")
LOG_FILE = os.getenv("BOT_LOG_FILE", "../bot.log")

# === Logging setup ===
logger = logging.getLogger("binance_bot")
logger.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

if not logger.handlers:
    fh = logging.FileHandler(LOG_FILE)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    ch = logging.StreamHandler()
    ch.setFormatter(formatter)
    logger.addHandler(ch)

# === Helper functions ===
def _get_timestamp():
    return int(time.time() * 1000)

def sign_payload(params: dict, secret: str):
    query = urllib.parse.urlencode(params, doseq=True)
    sig = hmac.new(secret.encode(), query.encode(), hashlib.sha256).hexdigest()
    return query + "&signature=" + sig

def send_signed_request(method: str, path: str, payload: dict):
    """Generic signed REST call for Futures endpoints."""
    if not API_KEY or not API_SECRET:
        raise ValueError("Missing API credentials in .env")

    url = BASE_URL.rstrip("/") + path
    payload = payload.copy()
    payload["timestamp"] = _get_timestamp()
    qs = sign_payload(payload, API_SECRET)

    headers = {
        "X-MBX-APIKEY": API_KEY,
        "Content-Type": "application/x-www-form-urlencoded",
    }

    logger.info(f"[SIGNED] {method} {url} payload={payload}")
    resp = requests.request(method.upper(), url + "?" + qs, headers=headers)
    logger.info(f"[RESP] {resp.status_code} {resp.text}")
    resp.raise_for_status()
    return resp.json()

# === 🔹 New: Algo Order Service Endpoints ===
# Effective Dec 2, 2025 per Binance announcement

def place_algo_order(payload: dict):
    """POST /fapi/v1/algoOrder"""
    return send_signed_request("POST", "/fapi/v1/algoOrder", payload)

def cancel_algo_order(symbol: str, algoId: str):
    """DELETE /fapi/v1/algoOrder"""
    return send_signed_request("DELETE", "/fapi/v1/algoOrder", {"symbol": symbol, "algoId": algoId})

def cancel_all_algo_orders(symbol: str = None):
    """DELETE /fapi/v1/algoOpenOrders"""
    payload = {}
    if symbol:
        payload["symbol"] = symbol
    return send_signed_request("DELETE", "/fapi/v1/algoOpenOrders", payload)

def get_algo_order(symbol: str, algoId: str):
    """GET /fapi/v1/algoOrder"""
    return send_signed_request("GET", "/fapi/v1/algoOrder", {"symbol": symbol, "algoId": algoId})

def get_open_algo_orders(symbol: str = None):
    """GET /fapi/v1/openAlgoOrders"""
    payload = {}
    if symbol:
        payload["symbol"] = symbol
    return send_signed_request("GET", "/fapi/v1/openAlgoOrders", payload)

def get_all_algo_orders(symbol: str = None):
    """GET /fapi/v1/allAlgoOrders"""
    payload = {}
    if symbol:
        payload["symbol"] = symbol
    return send_signed_request("GET", "/fapi/v1/allAlgoOrders", payload)

def send_public_request(method: str, path: str, params: dict = None):
    """
    Send an unsigned (public) request to Binance Futures Testnet.
    Use for endpoints like /fapi/v1/ping or /fapi/v1/time.
    """
    import requests

    url = BASE_URL.rstrip("/") + path
    logger.info(f"[PUBLIC] {method} {url} params={params}")
    resp = requests.request(method.upper(), url, params=params)
    logger.info(f"[RESP] {resp.status_code} {resp.text}")
    resp.raise_for_status()
    return resp.json()
