import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from whatsapp_agent.api import create_app
from whatsapp_agent.config import Settings


def client(tmp_path, **overrides):
    values = {
        "environment": "test",
        "database_path": str(tmp_path / "api.db"),
        "api_key": "a" * 32,
        "meta_app_secret": "secret" * 6,
        "meta_verify_token": "verify" * 6,
    } | overrides
    return TestClient(create_app(Settings(**values)))


def test_health_and_security_headers(tmp_path):
    response = client(tmp_path).get("/health/live")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["x-request-id"]


def test_simulator_requires_api_key(tmp_path):
    response = client(tmp_path).post(
        "/simulator/messages", json={"message_id": "m1", "sender_id": "234", "text": "hello"}
    )
    assert response.status_code == 401


def test_simulator_and_conversation(tmp_path):
    api = client(tmp_path)
    headers = {"X-API-Key": "a" * 32}
    response = api.post(
        "/simulator/messages",
        headers=headers,
        json={"message_id": "m1", "sender_id": "234", "text": "book appointment"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "awaiting_booking_details"
    conversation = api.get("/conversations/234", headers=headers).json()
    assert conversation["message_count"] == 1
    assert conversation["event_count"] == 1


def test_webhook_verification(tmp_path):
    api = client(tmp_path)
    response = api.get(
        "/webhooks/meta",
        params={"hub.mode": "subscribe", "hub.verify_token": "verify" * 6, "hub.challenge": "123"},
    )
    assert response.text == "123"
    denied = api.get(
        "/webhooks/meta",
        params={"hub.mode": "subscribe", "hub.verify_token": "wrong", "hub.challenge": "123"},
    )
    assert denied.status_code == 403


def test_signed_webhook(tmp_path):
    api = client(tmp_path)
    payload = {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {"id": "wamid.1", "from": "234", "type": "text", "text": {"body": "hello"}}
                            ]
                        }
                    }
                ]
            }
        ]
    }
    body = json.dumps(payload, separators=(",", ":")).encode()
    digest = hmac.new(("secret" * 6).encode(), body, hashlib.sha256).hexdigest()
    response = api.post(
        "/webhooks/meta",
        content=body,
        headers={"Content-Type": "application/json", "X-Hub-Signature-256": f"sha256={digest}"},
    )
    assert response.status_code == 202
    assert response.json() == {"accepted": 1, "delivered": 1}


def test_webhook_rejects_bad_signature_and_json(tmp_path):
    api = client(tmp_path)
    assert (
        api.post("/webhooks/meta", content=b"{}", headers={"X-Hub-Signature-256": "sha256=bad"}).status_code
        == 401
    )
    body = b"not-json"
    digest = hmac.new(("secret" * 6).encode(), body, hashlib.sha256).hexdigest()
    assert (
        api.post(
            "/webhooks/meta", content=body, headers={"X-Hub-Signature-256": f"sha256={digest}"}
        ).status_code
        == 400
    )


def test_request_size_limit(tmp_path):
    api = client(tmp_path, max_request_bytes=1024)
    response = api.post(
        "/simulator/messages",
        content=b"x" * 1025,
        headers={"Content-Length": "1025", "X-API-Key": "a" * 32},
    )
    assert response.status_code == 413


def test_rate_limit(tmp_path):
    api = client(tmp_path, rate_limit_per_minute=1)
    assert api.get("/health/live").status_code == 200
    assert api.get("/health/live").status_code == 429


def test_validation_rejects_empty_text(tmp_path):
    response = client(tmp_path).post(
        "/simulator/messages",
        headers={"X-API-Key": "a" * 32},
        json={"message_id": "m1", "sender_id": "234", "text": ""},
    )
    assert response.status_code == 422
