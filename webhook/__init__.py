"""Sign and verify HMAC-SHA256 webhooks of the form t=<unix>,v1=<hex>."""
import hashlib
import hmac

__all__ = ["sign_payload", "verify_signature"]


def _mac(secret, timestamp, payload):
    return hmac.new(secret.encode(), ("%d." % timestamp).encode() + payload.encode(), hashlib.sha256).hexdigest()


def sign_payload(payload, secret, timestamp):
    return "t=%d,v1=%s" % (timestamp, _mac(secret, timestamp, payload))


def verify_signature(payload, secret, header, now, tolerance=300):
    parts = [p.split("=", 1) for p in header.split(",") if "=" in p]
    ts = next((v for k, v in parts if k.strip() == "t"), None)
    sigs = [v.strip() for k, v in parts if k.strip() == "v1"]
    if ts is None or not ts.strip().isdigit() or not sigs:
        return {"valid": False, "reason": "header must contain t= and at least one v1="}
    timestamp = int(ts)
    if abs(now - timestamp) > tolerance:
        return {"valid": False, "reason": "timestamp outside the tolerance window", "timestamp": timestamp}
    expected = _mac(secret, timestamp, payload)
    if not any(hmac.compare_digest(expected, s) for s in sigs):
        return {"valid": False, "reason": "signature does not match", "timestamp": timestamp}
    return {"valid": True, "reason": None, "timestamp": timestamp}
