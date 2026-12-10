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
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        j = json.loads(r.read().decode())
    res = j["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    closes = [x for x in q["close"] if x is not None]
    highs = [x for x in q["high"] if x is not None]
    lows = [x for x in q["low"] if x is not None]
    opens = [x for x in q["open"] if x is not None]
    return closes, highs, lows, opens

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
    send("✅ TRAFI11 V3 ON\nPairs: EURUSD, USDJPY, CADJPY, GBPUSD, AUDUSD\nFibonacci + Market Structure + RSI")
    while True:
        try:
            for pair, sym in PAIRS.items():
                if time.time() - last_signal[pair] < 300:
                    continue
                closes, highs, lows, opens = get_data(sym)
                if len(closes) < 60:
                    continue
                swing_high = max(highs[-50:])
                swing_low = min(lows[-50:])
                price = closes[-1]
                r = rsi(closes)
                diff = swing_high - swing_low
                if diff == 0:
                    continue
                fib_50 = swing_high - diff * 0.50
                fib_618 = swing_high - diff * 0.618
                prev_high = max(highs[-10:-5])
                bos_up = price > prev_high
                prev_low = min(lows[-10:-5])
                bos_down = price < prev_low
                last_green = closes[-1] > opens[-1]
                last_red = closes[-1] < opens[-1]
                signal = None
                reason = ""
                in_golden_buy = fib_618 <= price <= fib_50
                if in_golden_buy and r < 35 and bos_up and last_green:
                    signal = "CALL 🟢"
                    reason = f"Fib Golden Zone + BOS Up + RSI {round(r,1)}"
                fib_50_down = swing_low + diff * 0.50
                fib_618_down = swing_low + diff * 0.618
                in_golden_sell = fib_50_down <= price <= fib_618_down
                if in_golden_sell and r > 65 and bos_down and last_red:
                    signal = "PUT 🔴"
                    reason = f"Fib Golden Zone + BOS Down + RSI {round(r,1)}"
                if signal:
                    last_signal[pair] = time.time()
                    msg = f"📈 TRAFI11 SIGNAL V3\n\nPair: {pair}\nDirection: {signal}\nRSI: {round(r,2)}\nReason: {reason}\n\n⏰ PORER candle e trade niba"
                    send(msg)
            time.sleep(60)
        except Exception as e:
            print("loop error", e)
            time.sleep(60)

threading.Thread(target=bot_loop, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
