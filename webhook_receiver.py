"""Minimal webhook receiver.

A webhook is the opposite of an API call: instead of YOU asking the provider for
data, the PROVIDER sends an HTTP POST to YOUR URL when something happens
(e.g. "a message arrived", "a payment was approved").

This receiver does what real providers (like Meta/WhatsApp) expect:
  1. GET  /webhook  -> verification handshake (echo back hub.challenge).
  2. POST /webhook  -> check the signature (HMAC SHA-256), log the event, reply 200 fast.
"""
import hashlib
import hmac
import json
import os
from datetime import datetime, timezone

from flask import Flask, abort, request

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "my-verify-token")
APP_SECRET = os.environ.get("APP_SECRET", "my-app-secret")
LOG_FILE = "events.log"


def valid_signature(raw_body: bytes, header: str) -> bool:
    """Header looks like: sha256=<hex digest>. Compare in constant time."""
    if not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(APP_SECRET.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.split("=", 1)[1])


@app.get("/webhook")
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge", "")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403


@app.post("/webhook")
def receive():
    raw = request.get_data()
    if not valid_signature(raw, request.headers.get("X-Hub-Signature-256", "")):
        abort(401)  # unsigned or tampered: do not trust it

    try:
        event = json.loads(raw)
    except ValueError:
        abort(400)  # signed but not valid JSON

    entry = {"received_at": datetime.now(timezone.utc).isoformat(), "event": event}
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print("Event received:", event)
    return {"status": "ok"}, 200  # answer quickly; process heavy work elsewhere


if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "5001")), debug=False)
