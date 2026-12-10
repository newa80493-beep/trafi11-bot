import os, time, threading, urllib.request, urllib.parse, json
from flask import Flask
from collections import deque

TOKEN = "8865779878:AAFwYQpnPV-CVrl84es6COTicterNIAsBkM"
CHAT_ID = "8019002728"

app = Flask(__name__)

@app.route("/")
def home():
    return "TRAFI11 Signal Bot Live!"

def send(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": msg}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)
    except Exception as e:
        print("send fail", e)

PAIRS = {
    "EURUSD_otc": "EURUSD=X",
    "GBPUSD_otc": "GBPUSD=X",
    "USDJPY_otc": "USDJPY=X",
    "AUDUSD_otc": "AUDUSD=X",
}

last_signal = {k: 0 for k in PAIRS}

def get_price(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        j = json.loads(r.read().decode())
    res = j["chart"]["result"][0]
    closes = [x for x in res["indicators"]["quote"][0]["close"] if x is not None]
    return closes

def rsi(closes, period=14):
    if len(closes) < period + 1:
        return 50
    gains = 0
    losses = 0
    for i in range(len(closes)-period, len(closes)):
        diff = closes[i] - closes[i-1]
        if diff > 0:
            gains += diff
        else:
            losses += -diff
    if losses == 0:
        return 100
    rs = (gains/period) / (losses/period)
    return 100 - (100 / (1 + rs))

def bot_loop():
    time.sleep(5)
    send("✅ TRAFI11 Signal Bot ON hoye geche\nPairs: EURUSD_otc, GBPUSD_otc, USDJPY_otc, AUDUSD_otc\nTF: 1 Min | RSI CALL <28 | PUT >72")
    while True:
        try:
            for pair, sym in PAIRS.items():
                if time.time() - last_signal[pair] < 300:
                    continue
                closes = get_price(sym)
                r = rsi(closes)
                print(pair, round(r, 2))
                signal = None
                if r < 28:
                    signal = "CALL 🟢"
                elif r > 72:
                    signal = "PUT 🔴"
                if signal:
                    last_signal[pair] = time.time()
                    msg = f"📈 TRAFI11 SIGNAL\n\nPair: {pair}\nTime: 1 Min\nDirection: {signal}\nRSI: {round(r,2)}\n\n⚠️ Demo signal - nijer analysis diye trade nio"
                    send(msg)
            time.sleep(60)
        except Exception as e:
            print("loop error", e)
            time.sleep(60)

threading.Thread(target=bot_loop, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
