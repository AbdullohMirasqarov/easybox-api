import os
import requests

BOT_TOKEN = "6824723033:AAHVUto00F4w7iTYRVNfCQbdikMSJ0VowNE"
CHAT_ID = "7149602547"

def send_telegram(text: str) -> None:
    if not BOT_TOKEN or not CHAT_ID:
        return  # MVP: sozlanmagan bo'lsa jim
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    try:
        requests.post(url, json=payload, timeout=7)
    except Exception:
        pass