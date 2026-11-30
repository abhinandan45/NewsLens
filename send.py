import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()


def send_telegram(text):
    url = f"https://api.telegram.org/bot{os.getenv('TG_TOKEN')}/sendMessage"
    data = {
        "chat_id": os.getenv("TG_CHAT_ID"),
        "text": text,
        "disable_web_page_preview": True,
    }
    try:
        r = requests.post(url, data=data, timeout=30)
        if r.status_code != 200:
            print("Telegram error:", r.status_code, r.text)
        return r.status_code == 200
    except Exception as e:
        print("Telegram fail:", e)
        return False


def send_all(parts):
    ok = True
    for p in parts:
        if not send_telegram(p):
            ok = False
        time.sleep(1)
    return ok


if __name__ == "__main__":
    print(send_telegram("NewsLens test ✅"))