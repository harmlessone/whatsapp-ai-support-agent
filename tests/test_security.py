import hashlib
import hmac

from whatsapp_agent.security import RateLimiter, redact_phone, secure_identifier, verify_meta_signature


def test_signature_verification():
    body = b'{"ok":true}'
    digest = hmac.new(b"secret", body, hashlib.sha256).hexdigest()
    assert verify_meta_signature(body, f"sha256={digest}", "secret")
    assert not verify_meta_signature(body, "sha256=bad", "secret")
    assert not verify_meta_signature(body, None, "secret")


def test_identifier_is_stable_and_not_plaintext():
    result = secure_identifier("2348012345678", "key")
    assert result == secure_identifier("2348012345678", "key")
    assert "2348012345678" not in result


def test_phone_redaction():
    assert redact_phone("+234 801 234 5678") == "***5678"
    assert redact_phone("12") == "***"


def test_rate_limiter():
    limiter = RateLimiter(2, 60)
    assert limiter.allow("a", 0)
    assert limiter.allow("a", 1)
    assert not limiter.allow("a", 2)
    assert limiter.allow("a", 60)
