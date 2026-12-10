import os, time, threading, urllib.request, urllib.parse, json
from flask import Flask

TOKEN = "8865779878:AAFwYQpnPV-CVrl84es6COTicterNIAsBkM"
CHAT_ID = "8019002728"

app = Flask(__name__)

@app.route("/")
def home():
    return "TRAFI11 V3 Live!"

def send(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": msg}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)
    except Exception as e:
        print("send fail", e)

PAIRS = {
    "EURUSD_otc": "EURUSD=X",
    "USDJPY_otc": "USDJPY=X",
    "CADJPY_otc": "CADJPY=X",
    "GBPUSD_otc": "GBPUSD=X",
    "AUDUSD_otc": "AUDUSD=X",
}

last_signal = {k: 0 for k in PAIRS}

def get_data(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
    req
