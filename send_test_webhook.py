"""Simulate a provider sending a signed webhook to our receiver.

Usage (receiver running on port 5001):
    python send_test_webhook.py            # valid signature -> 200
    python send_test_webhook.py bad        # wrong signature -> 401
"""
import hashlib
import hmac
import json
import os
import sys

import requests

URL = os.environ.get("WEBHOOK_URL", "http://127.0.0.1:5001/webhook")
APP_SECRET = os.environ.get("APP_SECRET", "my-app-secret")

payload = {"event": "message.received", "from": "593999999999", "text": "Hello, my booking is not synced"}
body = json.dumps(payload).encode()

secret = "wrong-secret" if len(sys.argv) > 1 and sys.argv[1] == "bad" else APP_SECRET
signature = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()

response = requests.post(
    URL,
    data=body,
    headers={"Content-Type": "application/json", "X-Hub-Signature-256": signature},
    timeout=10,
)
print("Status:", response.status_code, response.text.strip())
