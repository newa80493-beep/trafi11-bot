import urllib.request
import urllib.parse
import time
import threading
from flask import Flask
TOKEN="8865779878:AAFwYQpnPV-CVrl84es6COTicterNIAsBkM"
CHAT_ID="8019002728"
app=Flask(__name__)
def send(msg):
    url=f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data=urllib.parse.urlencode({"chat_id":CHAT_ID,"text":msg}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url,data=data),timeout=10)
        print("Sent")
    except Exception as e:
        print(e)
def bot_loop():
    time.sleep(5)
    send("Bot ON hoye geche ✅ TRAFI11 Render e cholche")
    while True:
        time.sleep(300)
        send("Bot ekhono ON ache ✅")
threading.Thread(target=bot_loop,daemon=True).start()
@app.route("/")
def home():
    return "Bot Running"
if __name__=="__main__":
    app.run(host="0.0.0.0",port=10000)
