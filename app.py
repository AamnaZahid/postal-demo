"""
Cleverways Postal API Demo
Proxies send/track calls to Postal and collects inbound webhook payloads.
"""

from __future__ import annotations

import os
import time
from collections import deque
from pathlib import Path
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

load_dotenv(Path(__file__).resolve().parent / ".env")

app = Flask(__name__, static_folder="static")

POSTAL_API_URL = os.getenv("POSTAL_API_URL", "http://postal.local:5000").rstrip("/")
POSTAL_API_KEY = os.getenv("POSTAL_API_KEY", "")
POSTAL_FROM = os.getenv("POSTAL_FROM", "Cleverways Demo <noreply@postal.local>")
DEMO_PORT = int(os.getenv("DEMO_PORT", "8080"))

# In-memory inbox for webhook payloads (demo only)
INBOX: deque[dict] = deque(maxlen=50)


def postal_headers() -> dict[str, str]:
    return {
        "X-Server-API-Key": POSTAL_API_KEY,
        "Content-Type": "application/json",
    }


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.get("/")
def index():
    return send_from_directory("static", "index.html")


@app.get("/api/config")
def config():
    return jsonify(
        {
            "postal_url": POSTAL_API_URL,
            "from_default": POSTAL_FROM,
            "api_key_configured": bool(POSTAL_API_KEY),
        }
    )


@app.post("/api/send")
def send_message():
    if not POSTAL_API_KEY:
        return jsonify({"ok": False, "error": "POSTAL_API_KEY not set in .env"}), 400

    body = request.get_json(force=True) or {}
    payload = {
        "to": [body.get("to", "").strip()],
        "from": body.get("from") or POSTAL_FROM,
        "subject": body.get("subject", "Cleverways Postal Demo"),
        "plain_body": body.get("plain_body", ""),
        "html_body": body.get("html_body") or None,
        "tag": body.get("tag", "cleverways-demo"),
    }
    if body.get("reply_to"):
        payload["reply_to"] = body["reply_to"]

    payload["to"] = [addr for addr in payload["to"] if addr]
    if not payload["to"]:
        return jsonify({"ok": False, "error": "Recipient email is required"}), 400
    if not payload["plain_body"] and not payload["html_body"]:
        return jsonify({"ok": False, "error": "Message body is required"}), 400

    try:
        resp = requests.post(
            f"{POSTAL_API_URL}/api/v1/send/message",
            headers=postal_headers(),
            json=payload,
            timeout=30,
        )
        data = resp.json()
    except requests.RequestException as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502

    ok = data.get("status") == "success"
    return jsonify(
        {
            "ok": ok,
            "postal": data,
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
    ), (200 if ok else 422)


@app.post("/api/message")
def get_message():
    if not POSTAL_API_KEY:
        return jsonify({"ok": False, "error": "POSTAL_API_KEY not set in .env"}), 400

    body = request.get_json(force=True) or {}
    message_id = body.get("id")
    if message_id is None:
        return jsonify({"ok": False, "error": "Message id is required"}), 400

    try:
        resp = requests.post(
            f"{POSTAL_API_URL}/api/v1/messages/message",
            headers=postal_headers(),
            json={"id": message_id, "_expansions": True},
            timeout=30,
        )
        data = resp.json()
    except requests.RequestException as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502

    ok = data.get("status") == "success"
    return jsonify({"ok": ok, "postal": data}), (200 if ok else 422)


@app.post("/webhook/postal")
def postal_webhook():
    """Postal POSTs here when you configure a webhook in the mail server UI."""
    payload = request.get_json(force=True, silent=True) or {
        "raw": request.get_data(as_text=True),
    }
    entry = {
        "id": len(INBOX) + 1,
        "received_at": datetime.now(timezone.utc).isoformat(),
        "event": payload.get("event") or payload.get("status") or "webhook",
        "payload": payload,
    }
    INBOX.appendleft(entry)
    return jsonify({"status": "success"})


@app.get("/api/inbox")
def inbox():
    return jsonify({"count": len(INBOX), "messages": list(INBOX)})


@app.post("/api/inbox/demo")
def demo_inbound():
    """Simulates an inbound webhook for presentations without live MX/DNS."""
    sample = {
        "event": "MessageReceived",
        "timestamp": time.time(),
        "payload": {
            "message": {
                "id": 42,
                "token": "demo-token",
                "from": "customer@example.com",
                "subject": "Demo inbound message",
                "plain_body": "This is what Postal sends to your webhook when mail arrives.",
            }
        },
    }
    entry = {
        "id": len(INBOX) + 1,
        "received_at": datetime.now(timezone.utc).isoformat(),
        "event": "MessageReceived (simulated)",
        "payload": sample,
    }
    INBOX.appendleft(entry)
    return jsonify({"ok": True, "entry": entry})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=DEMO_PORT, debug=True)
