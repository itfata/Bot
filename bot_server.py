from flask import Flask, request, jsonify
import os
import requests

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response

# Set these before running:
# export TG_BOT_TOKEN="YOUR_TOKEN"
# export TG_CHAT_ID="YOUR_CHAT_ID"
# or replace the placeholders below (not recommended to commit tokens)
TG_BOT_TOKEN = os.getenv("TG_BOT_TOKEN", "YOUR_BOT_TOKEN")
TG_CHAT_ID = os.getenv("TG_CHAT_ID", "YOUR_CHAT_ID")


def send_telegram_message(text: str) -> None:
    if TG_BOT_TOKEN == "YOUR_BOT_TOKEN" or TG_CHAT_ID == "YOUR_CHAT_ID":
        raise RuntimeError("Telegram token/chat_id not set")

    url = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TG_CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()


@app.route("/lead", methods=["POST", "OPTIONS"])
def lead():
    if request.method == "OPTIONS":
        return ("", 204)
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    contact = (data.get("contact") or "").strip()
    course = (data.get("course") or "").strip()
    lang = (data.get("lang") or "").strip().lower()

    if not name or not contact or not course:
        return jsonify({"ok": False, "error": "missing fields"}), 400

    lang_label = "EN buyer" if lang == "en" else "UK buyer"

    msg = (
        f"<b>New lead</b> ({lang_label})\n"
        f"<b>Name:</b> {name}\n"
        f"<b>Contact:</b> {contact}\n"
        f"<b>Course:</b> {course}"
    )

    send_telegram_message(msg)
    return jsonify({"ok": True})


if __name__ == "__main__":
    # Run: python3 bot_server.py
    app.run(host="0.0.0.0", port=8000)
