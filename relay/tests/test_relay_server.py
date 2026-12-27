"""Tests for the TA-Mind relay service (no network, no real Gemini calls)."""
from __future__ import annotations

import base64
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import relay_server  # noqa: E402

# Smallest valid 1x1 PNG (used as fake page image).
PNG_1PX_B64 = base64.b64encode(
    bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
        "0000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082"
    )
).decode("ascii")
PNG_1PX = base64.b64decode(PNG_1PX_B64)


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("RELAY_DB_PATH", str(tmp_path / "relay.sqlite3"))
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "3")
    monkeypatch.setenv("IP_DAILY_LIMIT", "5")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "30")
    monkeypatch.setenv("MAX_IMAGES", "12")
    monkeypatch.setenv("MAX_BODY_MB", "45")
    monkeypatch.setenv("TZ_OFFSET_HOURS", "3")
    return tmp_path


@pytest.fixture()
def client(env):
    return TestClient(relay_server.app)


@pytest.fixture()
def fake_gemini(monkeypatch):
    calls: list[dict] = []

    async def fake(prompt, images, output_schema):
        calls.append({"prompt": prompt, "images": images, "output_schema": output_schema})
        return '{"ok": true}', {
            "model": "gemini-3.5-flash-lite",
            "latency_ms": 12,
            "prompt_tokens": 5,
            "output_tokens": 2,
        }

    monkeypatch.setattr(relay_server, "_call_gemini", fake)
    return calls


def _payload(device: str = "dev-aaa", images: list | None = None, **extra) -> dict:
    data = {
        "device_id": device,
        "prompt": "قيّم هذا التقرير",
        "images": images if images is not None else [{"mime_type": "image/png", "data": PNG_1PX_B64}],
        "output_schema": {"type": "object", "properties": {"a": {"type": "string"}}},
        "app_version": "0.1.0",
    }
    data.update(extra)
    return data


def _post(client: TestClient, payload: dict | None = None, ip: str | None = None, device: str = "dev-aaa"):
    headers = {"X-Forwarded-For": ip} if ip else {}
    return client.post("/relay/generate", json=payload or _payload(device=device), headers=headers)


def _status(client: TestClient, device: str = "dev-aaa", ip: str | None = None) -> dict:
    headers = {"X-Forwarded-For": ip} if ip else {}
    r = client.get("/relay/status", params={"device_id": device}, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


# --------------------------------------------------------------------------- basics
def test_health_and_root(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "service": "ta-mind-relay", "version": "0.1.0"}
    r = client.get("/")
    assert r.json()["service"] == "ta-mind-relay"


def test_status_initial(client):
    body = _status(client)
    assert body["status"] == "ok"
    assert body["gemini_configured"] is True
    assert body["model"] == "gemini-3.5-flash-lite"
    assert body["limits"] == {"device_daily": 3, "ip_daily": 5, "global_daily": 30}
    usage = body["usage"]
    assert usage["device_used"] == 0
    assert usage["device_remaining"] == 3
    assert usage["ip_used"] == 0
    assert usage["ip_remaining"] == 5
    assert usage["global_used"] == 0
    assert usage["global_remaining"] == 30
    # Never expose the key.
    assert "test-key-not-real" not in str(body)


def test_status_without_device_id(client):
    r = client.get("/relay/status")
    assert r.status_code == 200
    usage = r.json()["usage"]
    assert usage["device_used"] is None
    assert usage["device_remaining"] is None
    assert usage["global_used"] == 0


# --------------------------------------------------------------------------- generate
def test_generate_success_and_usage(client, fake_gemini):
    r = _post(client)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["text"] == '{"ok": true}'
    assert body["usage"]["model"] == "gemini-3.5-flash-lite"
    assert body["usage"]["prompt_tokens"] == 5

    # The fake received decoded image bytes + the prompt + the schema.
    assert len(fake_gemini) == 1
    call = fake_gemini[0]
    assert call["prompt"] == "قيّم هذا التقرير"
    assert call["images"] == [(PNG_1PX, "image/png")]
    assert call["output_schema"]["type"] == "object"

    usage = _status(client)["usage"]
    assert usage["device_used"] == 1
    assert usage["device_remaining"] == 2
    assert usage["ip_used"] == 1
    assert usage["global_used"] == 1
    assert usage["global_remaining"] == 29


def test_generate_empty_images_is_allowed(client, fake_gemini):
    r = _post(client, _payload(images=[]))
    assert r.status_code == 200, r.text
    assert fake_gemini[0]["images"] == []


def test_generate_without_output_schema(client, fake_gemini):
    payload = _payload()
    payload.pop("output_schema")
    r = _post(client, payload)
    assert r.status_code == 200, r.text
    assert fake_gemini[0]["output_schema"] is None


# --------------------------------------------------------------------------- limits
def test_device_daily_limit(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "2")
    monkeypatch.setenv("IP_DAILY_LIMIT", "10")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")
    assert _post(client, ip="10.0.0.1").status_code == 200
    assert _post(client, ip="10.0.0.1").status_code == 200
    r = _post(client, ip="10.0.0.1")
    assert r.status_code == 429
    assert r.json()["scope"] == "device"
    assert "هذا الجهاز" in r.json()["detail"]
    assert len(fake_gemini) == 2

    # Another device on the same network still has quota.
    r = _post(client, _payload(device="dev-bbb"), ip="10.0.0.1")
    assert r.status_code == 200

    # Status: device quota exhausted, remaining 0.
    usage = _status(client, ip="10.0.0.1")["usage"]
    assert usage["device_used"] == 2
    assert usage["device_remaining"] == 0


def test_ip_daily_limit(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "10")
    monkeypatch.setenv("IP_DAILY_LIMIT", "1")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")
    assert _post(client, _payload(device="dev-aaa"), ip="10.0.0.2").status_code == 200
    r = _post(client, _payload(device="dev-bbb"), ip="10.0.0.2")
    assert r.status_code == 429
    assert r.json()["scope"] == "ip"
    assert "شبكتك" in r.json()["detail"]
    # A different network is fine.
    assert _post(client, _payload(device="dev-bbb"), ip="10.0.0.3").status_code == 200


def test_global_daily_limit(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "10")
    monkeypatch.setenv("IP_DAILY_LIMIT", "10")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "1")
    assert _post(client, _payload(device="dev-aaa"), ip="10.0.0.4").status_code == 200
    r = _post(client, _payload(device="dev-bbb"), ip="10.0.0.5")
    assert r.status_code == 429
    assert r.json()["scope"] == "global"
    assert "اليومي العام" in r.json()["detail"]


def test_negative_limit_disables_cap(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "-1")
    monkeypatch.setenv("IP_DAILY_LIMIT", "-1")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")
    for _ in range(4):
        assert _post(client).status_code == 200
    usage = _status(client)["usage"]
    assert usage["device_remaining"] is None
    assert usage["ip_remaining"] is None
    assert usage["device_used"] == 4
    assert usage["global_remaining"] == 6


def test_spoofed_forwarded_for_is_ignored(client, fake_gemini, monkeypatch):
    """The last X-Forwarded-For entry (added by the proxy) is the trusted client IP."""
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "10")
    monkeypatch.setenv("IP_DAILY_LIMIT", "1")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")
    assert _post(client, _payload(device="dev-aaa"), ip="10.0.0.9").status_code == 200
    r = _post(client, _payload(device="dev-bbb"), ip="1.2.3.4, 10.0.0.9")
    assert r.status_code == 429
    assert r.json()["scope"] == "ip"


def test_day_rollover_resets_quota(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "1")
    monkeypatch.setenv("IP_DAILY_LIMIT", "10")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")
    assert _post(client).status_code == 200
    assert _post(client).status_code == 429
    monkeypatch.setattr(relay_server, "_today", lambda: "2099-01-01")
    assert _post(client).status_code == 200


# --------------------------------------------------------------------------- refunds & errors
def test_upstream_failure_refunds_quota(client, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "1")
    monkeypatch.setenv("IP_DAILY_LIMIT", "10")
    monkeypatch.setenv("GLOBAL_DAILY_LIMIT", "10")

    async def boom(prompt, images, output_schema):
        raise RuntimeError("upstream down")

    monkeypatch.setattr(relay_server, "_call_gemini", boom)
    r = _post(client)
    assert r.status_code == 502
    assert "لن يُحتسب" in r.json()["detail"]

    usage = _status(client)["usage"]
    assert usage["device_used"] == 0
    assert usage["ip_used"] == 0
    assert usage["global_used"] == 0

    # Quota is intact → a working upstream succeeds.
    async def ok(prompt, images, output_schema):
        return '{"ok": true}', {"model": "m"}

    monkeypatch.setattr(relay_server, "_call_gemini", ok)
    assert _post(client).status_code == 200
    assert _post(client).status_code == 429


def test_upstream_rate_limit_maps_to_503(client, monkeypatch):
    monkeypatch.setenv("DEVICE_DAILY_LIMIT", "1")

    class Upstream429(Exception):
        code = 429

    async def limited(prompt, images, output_schema):
        raise Upstream429("quota")

    monkeypatch.setattr(relay_server, "_call_gemini", limited)
    r = _post(client)
    assert r.status_code == 503
    assert "مشغولة" in r.json()["detail"]
    assert _status(client)["usage"]["device_used"] == 0


def test_upstream_timeout_maps_to_504_and_refunds(client, monkeypatch):
    async def slow(prompt, images, output_schema):
        raise relay_server.RelayUpstreamError("تأخر", 504)

    monkeypatch.setattr(relay_server, "_call_gemini", slow)
    r = _post(client)
    assert r.status_code == 504
    assert _status(client)["usage"]["device_used"] == 0


def test_missing_gemini_key_returns_503_without_consuming_quota(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    r = _post(client)
    assert r.status_code == 503
    assert "غير مهيأة" in r.json()["detail"]
    assert len(fake_gemini) == 0
    assert _status(client)["usage"]["device_used"] == 0
    assert _status(client)["gemini_configured"] is False


# --------------------------------------------------------------------------- validation
@pytest.mark.parametrize("bad_id", ["", "   ", "has space", "bad/id", "x" * 200, "عربي"])
def test_invalid_device_id_rejected(client, fake_gemini, bad_id):
    payload = _payload()
    payload["device_id"] = bad_id
    r = client.post("/relay/generate", json=payload)
    assert r.status_code == 400
    assert "device_id" in r.json()["detail"]
    assert len(fake_gemini) == 0


def test_missing_prompt_rejected(client, fake_gemini):
    r = _post(client, _payload(prompt="   "))
    assert r.status_code == 400
    assert "prompt" in r.json()["detail"]


def test_too_many_images_rejected(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("MAX_IMAGES", "1")
    two = [{"mime_type": "image/png", "data": PNG_1PX_B64}] * 2
    r = _post(client, _payload(images=two))
    assert r.status_code == 413
    assert "عدد الصور" in r.json()["detail"]


def test_bad_base64_rejected(client, fake_gemini):
    r = _post(client, _payload(images=[{"mime_type": "image/png", "data": "not-base64!!"}]))
    assert r.status_code == 400
    assert "Base64" in r.json()["detail"]


def test_unsupported_mime_rejected(client, fake_gemini):
    r = _post(client, _payload(images=[{"mime_type": "application/pdf", "data": PNG_1PX_B64}]))
    assert r.status_code == 400
    assert "نوع صورة" in r.json()["detail"]


def test_non_json_body_rejected(client):
    r = client.post("/relay/generate", content=b"not json", headers={"Content-Type": "application/json"})
    assert r.status_code == 400
    assert "JSON" in r.json()["detail"]


def test_oversized_body_rejected(client, fake_gemini, monkeypatch):
    monkeypatch.setenv("MAX_BODY_MB", "1")
    big = _payload(prompt="ا" * 1_500_000)
    r = client.post("/relay/generate", json=big)
    assert r.status_code == 413
    assert "حجم الطلب" in r.json()["detail"]
    assert len(fake_gemini) == 0
