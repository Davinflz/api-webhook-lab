"""Automated tests for the receiver. Run: python -m pytest -q   (pip install pytest)"""
import hashlib
import hmac
import json

import webhook_receiver as wr

client = wr.app.test_client()


def sign(body: bytes, secret: str = wr.APP_SECRET) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def test_verification_ok():
    r = client.get("/webhook", query_string={"hub.mode": "subscribe", "hub.verify_token": wr.VERIFY_TOKEN, "hub.challenge": "1234"})
    assert r.status_code == 200 and r.get_data(as_text=True) == "1234"


def test_verification_wrong_token():
    r = client.get("/webhook", query_string={"hub.mode": "subscribe", "hub.verify_token": "nope", "hub.challenge": "1"})
    assert r.status_code == 403


def test_valid_event_accepted(tmp_path, monkeypatch):
    monkeypatch.setattr(wr, "LOG_FILE", str(tmp_path / "events.log"))
    body = json.dumps({"event": "test"}).encode()
    r = client.post("/webhook", data=body, headers={"X-Hub-Signature-256": sign(body), "Content-Type": "application/json"})
    assert r.status_code == 200


def test_bad_signature_rejected():
    body = json.dumps({"event": "test"}).encode()
    r = client.post("/webhook", data=body, headers={"X-Hub-Signature-256": sign(body, "wrong"), "Content-Type": "application/json"})
    assert r.status_code == 401


def test_missing_signature_rejected():
    r = client.post("/webhook", data=b"{}", headers={"Content-Type": "application/json"})
    assert r.status_code == 401
