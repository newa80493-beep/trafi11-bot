import os, time, threading, urllib.request, urllib.parse, json, datetime
from flask import Flask

TOKEN = "8865779878:AAFwYQpnPV-CVrl84es6COTicterNIAsBkM"
CHAT_IDS = ["8019002728", "7411205571"]

app = Flask(__name__)

@app.route("/")
def home():
    return "TRAFI11 V3 Pro Live"

def send(msg):
    for CHAT_ID in CHAT_IDS:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": msg}).encode()
        try:
            urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=10)
        except Exception as e:
            print("send fail", e)

# 70% Target - Sudhu 5ta Strong Pair
PAIRS = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "EURJPY": "EURJPY=X",
    "GBPJPY": "GBPJPY=X",
}

last_signal = {k: 0 for k in PAIRS}
pending = {}
daily_win = 0
daily_loss = 0
daily_list = []
summary_sent = ""

def get_data(symbol, interval):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval={interval}&range=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        j = json.loads(r.read().decode())
    res = j["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    closes = [x for x in q["close"] if x is not None]
    opens = [x for x in q["open"] if x is not None]
    return closes, opens

def calc_ema(closes, period):
    if len(closes) < period:
        return None
    k = 2 / (period + 1)
    ema = closes[0]
    for c in closes[1:]:
        ema = c * k + ema * (1 - k)
    return ema

def calc_rsi(closes, period=14):
    if len(closes) < period + 1:
        return 50
    gains = 0
    losses = 0
    for i in range(-period, 0):
        diff = closes[i] - closes[i-1]
        if diff > 0:
            gains += diff
        else:
            losses += -diff
    avg_gain = gains / period
    avg_loss = losses / period
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def check_result():
    global daily_win, daily_loss
    for pair, info in list(pending.items()):
        if time.time() - info["time"] < 360:
            continue
        try:
            closes, opens = get_data(info["sym"], "5m")
            nxt = closes[-1]
            win = (info["dir"] == "CALL" and nxt > info["entry"]) or (info["dir"] == "PUT" and nxt < info["entry"])
            if win:
                daily_win += 1
                daily_list.append(f"✅ {pair} {info['dir']} WIN")
                send(f"✅ RESULT V3 PRO: {pair} {info['dir']} WIN 🟢")
            else:
                daily_loss += 1
                daily_list.append(f"❌ {pair} {info['dir']} LOSS")
                send(f"❌ RESULT V3 PRO: {pair} {info['dir']} LOSS 🔴 - 1 MTG nite paro")
            del pending[pair]
        except:
            del pending[pair]

def daily_summary():
    global daily_win, daily_loss, daily_list, summary_sent
    now = datetime.datetime.now() + datetime.timedelta(hours=6)
    today = now.strftime("%Y-%m-%d")
    if now.hour == 23 and now.minute >= 59 and summary_sent != today:
        summary_sent = today
        total = daily_win + daily_loss
        rate = int(daily_win * 100 / total) if total > 0 else 0
        detail = "\n".join(daily_list[-30:]) if daily_list else "Ajke kono signal chilo na"
        send(f"📊 V3 PRO DIN SESH REPORT - {today}\n\nTotal Signal: {total}\n✅ Win: {daily_win}\n❌ Loss: {daily_loss}\n📈 Win Rate: {rate}%\n\n{detail}")
        daily_win = 0
        daily_loss = 0
        daily_list = []

def bot_loop():
    time.sleep(5)
    send("✅ TRAFI11 V3 PRO ON\n5 Min - 70% Target\n15M Trend + 5M Entry + EMA50 + RSI + Candle\n5 Pair - Signal Kom, Quality Besi")
    while True:
        try:
            check_result()
            daily_summary()
            for pair, sym in PAIRS.items():
                if time.time() - last_signal[pair] < 600:
                    continue
                closes5, opens5 = get_data(sym, "5m")
                closes15, opens15 = get_data(sym, "15m")
                if len(closes5) < 55 or len(closes15) < 55:
                    continue
                ema9 = calc_ema(closes5, 9)
                ema21 = calc_ema(closes5, 21)
                ema50_5 = calc_ema(closes5, 50)
                ema50_15 = calc_ema(closes15, 50)
                rsi = calc_rsi(closes5)
                last_close = closes5[-1]
                last_open = opens5[-1]
                last_close15 = closes15[-1]
                is_green = last_close > last_open
                is_red = last_close < last_open
                # 15M Trend UP?
                trend_up_15 = last_close15 > ema50_15
                trend_down_15 = last_close15 < ema50_15
                signal = None
                reason = ""
                # CALL: 15M UP + 5M EMA UP + Price > EMA50 + RSI 52-60 + Green
                if trend_up_15 and ema9 > ema21 and last_close > ema50_5 and 52 < rsi < 60 and is_green:
                    signal = "CALL"
                    reason = f"15M UP + EMA UP + RSI {round(rsi,1)} + Green"
                # PUT: 15M DOWN + 5M EMA DOWN + Price < EMA50 + RSI 40-48 + Red
                elif trend_down_15 and ema9 < ema21 and last_close < ema50_5 and 40 < rsi < 48 and is_red:
                    signal = "PUT"
                    reason = f"15M DOWN + EMA DOWN + RSI {round(rsi,1)} + Red"
                if signal:
                    last_signal[pair] = time.time()
                    pending[pair] = {"dir": signal, "entry": last_close, "time": time.time(), "sym": sym}
                    emoji = "🟢" if signal == "CALL" else "🔴"
                    send(f"📈 TRAFI11 SIGNAL V3 PRO\n\nPair: {pair}\nTime: 5 Min\nDirection: {signal} {emoji}\nReason: {reason}\n\n⏰ EI choloman 5 Min candle e trade niba - Max 1 MTG\n⚠️ Din e 5-6 tar besi trade nio na")
            time.sleep(60)
        except Exception as e:
            print("loop", e)
            time.sleep(60)

threading.Thread(target=bot_loop, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
