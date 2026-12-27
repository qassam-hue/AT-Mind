"""Tests for local settings, the desktop app (static UI + API), and the relay status proxy."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import desktop_app
from app.core import local_config
from app.core.config import settings
from app.desktop_app import create_desktop_app
from app.mvp_app import app as mvp_app

CASE = Path(__file__).resolve().parents[2] / "samples" / "golden-set" / "case_01"
FAKE_KEY = "AIzaTESTKEY0123456789abcdefghijklmnop"


@pytest.fixture()
def isolated(monkeypatch, tmp_path):
    """Fresh config dir, no env key, no relay URL — independent of the developer's .env."""
    monkeypatch.setenv("TA_MIND_CONFIG_DIR", str(tmp_path / "cfg"))
    monkeypatch.setattr(local_config, "ENV_GEMINI_API_KEY", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "relay_url", "")
    monkeypatch.setattr(settings, "ai_provider", "")
    return tmp_path


@pytest.fixture()
def client(isolated):
    return TestClient(mvp_app)


def _files():
    return {
        "manual": ("manual.pdf", (CASE / "manual.pdf").read_bytes(), "application/pdf"),
        "submission": ("submission.pdf", (CASE / "submission.pdf").read_bytes(), "application/pdf"),
        "persona": ("persona.json", (CASE / "persona.json").read_bytes(), "application/json"),
    }


# --------------------------------------------------------------------------- local config
def test_config_roundtrip_and_mask(isolated):
    assert local_config.load_local_config() == {}
    local_config.save_local_config({"gemini_api_key": FAKE_KEY})
    assert local_config.load_local_config()["gemini_api_key"] == FAKE_KEY
    assert local_config.config_path().parent == isolated / "cfg"
    assert local_config.mask_key(FAKE_KEY) == "••••mnop"
    assert local_config.mask_key("") is None
    assert local_config.mask_key(None) is None
    assert local_config.mask_key("short") == "••••"


def test_apply_local_config_overrides_and_restores(isolated, monkeypatch):
    monkeypatch.setattr(local_config, "ENV_GEMINI_API_KEY", "env-key-value")
    local_config.apply_local_config()
    assert settings.gemini_api_key == "env-key-value"

    local_config.save_local_config({"gemini_api_key": FAKE_KEY})
    local_config.apply_local_config()
    assert settings.gemini_api_key == FAKE_KEY

    local_config.save_local_config({})
    local_config.apply_local_config()
    assert settings.gemini_api_key == "env-key-value"


# --------------------------------------------------------------------------- settings API
def test_settings_initial_state(client):
    r = client.get("/settings")
    assert r.status_code == 200
    body = r.json()
    assert body["personal_key_saved"] is False
    assert body["personal_key_hint"] is None
    assert body["real_provider"] == ""
    assert body["relay_configured"] is False
    assert body["version"] == "0.1.0"


def test_settings_relay_only(client, monkeypatch):
    monkeypatch.setattr(settings, "relay_url", "https://relay.example.com/")
    body = client.get("/settings").json()
    assert body["real_provider"] == "relay"
    assert body["relay_configured"] is True
    assert body["relay_url"] == "https://relay.example.com"


def test_settings_save_and_clear_key(client):
    r = client.put("/settings", json={"gemini_api_key": f"  {FAKE_KEY}  "})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["personal_key_saved"] is True
    assert body["personal_key_hint"] == "••••mnop"
    assert body["real_provider"] == "gemini"
    # The full key must never be returned.
    assert FAKE_KEY not in r.text
    assert settings.gemini_api_key == FAKE_KEY
    saved = json.loads(local_config.config_path().read_text(encoding="utf-8"))
    assert saved["gemini_api_key"] == FAKE_KEY

    # Persisted across reads.
    assert client.get("/settings").json()["personal_key_saved"] is True

    # Empty string clears the key.
    r = client.put("/settings", json={"gemini_api_key": ""})
    assert r.status_code == 200
    body = r.json()
    assert body["personal_key_saved"] is False
    assert body["personal_key_hint"] is None
    assert body["real_provider"] == ""
    assert settings.gemini_api_key == ""
    assert "gemini_api_key" not in local_config.load_local_config()


def test_settings_personal_key_wins_over_relay(client, monkeypatch):
    monkeypatch.setattr(settings, "relay_url", "https://relay.example.com")
    assert client.get("/settings").json()["real_provider"] == "relay"
    client.put("/settings", json={"gemini_api_key": FAKE_KEY})
    assert client.get("/settings").json()["real_provider"] == "gemini"
    client.put("/settings", json={"gemini_api_key": ""})
    assert client.get("/settings").json()["real_provider"] == "relay"


def test_settings_deleting_key_falls_back_to_env_key(client, monkeypatch):
    monkeypatch.setattr(local_config, "ENV_GEMINI_API_KEY", "env-key-value")
    client.put("/settings", json={"gemini_api_key": FAKE_KEY})
    assert client.get("/settings").json()["personal_key_saved"] is True
    r = client.put("/settings", json={"gemini_api_key": ""})
    assert r.json()["personal_key_saved"] is False
    assert r.json()["server_key_available"] is True
    assert r.json()["real_provider"] == "gemini"
    assert settings.gemini_api_key == "env-key-value"


@pytest.mark.parametrize("bad", ["short", "has space inside the key value 123456", "مفتاح" * 10, "x" * 250])
def test_settings_invalid_key_rejected(client, bad):
    r = client.put("/settings", json={"gemini_api_key": bad})
    assert r.status_code == 400
    assert "غير صالح" in r.json()["detail"]
    assert client.get("/settings").json()["personal_key_saved"] is False


def test_settings_null_key_is_noop(client):
    r = client.put("/settings", json={"gemini_api_key": None})
    assert r.status_code == 200
    assert r.json()["personal_key_saved"] is False


# --------------------------------------------------------------------------- service status
def test_service_status_no_relay(client):
    r = client.get("/service-status", params={"device_id": "dev-aaa"})
    assert r.status_code == 200
    body = r.json()
    assert body["real_provider"] == ""
    assert body["relay"] is None
    assert body["relay_error"] is None


def test_service_status_probes_relay(client, monkeypatch):
    calls: list[tuple[str, str]] = []

    async def fake_probe(relay_url: str, device_id: str):
        calls.append((relay_url, device_id))
        return {"status": "ok", "service": "ta-mind-relay", "usage": {"device_remaining": 2}}, None

    monkeypatch.setattr("app.api.settings._probe_relay", fake_probe)
    monkeypatch.setattr(settings, "relay_url", "https://relay.example.com")

    body = client.get("/service-status", params={"device_id": "dev-aaa"}).json()
    assert calls == [("https://relay.example.com", "dev-aaa")]
    assert body["real_provider"] == "relay"
    assert body["relay"]["usage"]["device_remaining"] == 2
    assert body["relay_error"] is None

    # probe=false skips the network call.
    calls.clear()
    body = client.get("/service-status", params={"device_id": "dev-aaa", "probe": "false"}).json()
    assert calls == []
    assert body["relay"] is None


def test_service_status_personal_key_skips_probe(client, monkeypatch):
    async def fail_probe(relay_url: str, device_id: str):
        raise AssertionError("relay must not be probed when a personal key is active")

    monkeypatch.setattr("app.api.settings._probe_relay", fail_probe)
    monkeypatch.setattr(settings, "relay_url", "https://relay.example.com")
    client.put("/settings", json={"gemini_api_key": FAKE_KEY})
    body = client.get("/service-status", params={"device_id": "dev-aaa"}).json()
    assert body["real_provider"] == "gemini"
    assert body["relay"] is None
    assert body["relay_error"] is None


def test_probe_timeout_covers_render_cold_start():
    # Render free instances need up to ~1 minute to wake up; the probe must wait longer than that.
    from app.api import settings as settings_api

    assert settings_api.RELAY_PROBE_TIMEOUT_SECONDS >= 60


def test_service_status_reports_probe_error(client, monkeypatch):
    async def err_probe(relay_url: str, device_id: str):
        return None, "تعذّر الاتصال بخدمة التقييم."

    monkeypatch.setattr("app.api.settings._probe_relay", err_probe)
    monkeypatch.setattr(settings, "relay_url", "https://relay.example.com")
    body = client.get("/service-status").json()
    assert body["relay"] is None
    assert body["relay_error"] == "تعذّر الاتصال بخدمة التقييم."


# --------------------------------------------------------------------------- desktop app
@pytest.fixture()
def web_dir(tmp_path):
    web = tmp_path / "web"
    (web / "evaluation").mkdir(parents=True)
    (web / "new").mkdir()
    (web / "settings").mkdir()
    (web / "index.html").write_text("<html>HOME</html>", encoding="utf-8")
    (web / "evaluation" / "index.html").write_text("<html>EVALUATION</html>", encoding="utf-8")
    (web / "new" / "index.html").write_text("<html>NEW</html>", encoding="utf-8")
    (web / "settings" / "index.html").write_text("<html>SETTINGS</html>", encoding="utf-8")
    return web


@pytest.fixture()
def desktop(web_dir, isolated):
    return TestClient(create_desktop_app(web_dir))


def test_desktop_missing_web_dir_fails(tmp_path, isolated):
    with pytest.raises(RuntimeError):
        create_desktop_app(tmp_path / "nope")


def test_desktop_health(desktop):
    r = desktop.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["service"] == desktop_app.SERVICE_NAME
    assert body["version"] == "0.1.0"


def test_desktop_serves_static_pages(desktop):
    assert "HOME" in desktop.get("/").text
    assert "NEW" in desktop.get("/new/").text
    assert "SETTINGS" in desktop.get("/settings/").text
    # Extensionless route redirects to the trailing slash.
    r = desktop.get("/new", follow_redirects=False)
    assert r.status_code in (301, 302, 307, 308)
    assert r.headers["location"].endswith("/new/")
    r = desktop.get("/new/", follow_redirects=False)
    assert r.status_code == 200 and "NEW" in r.text
    # Unknown path → 404.
    assert desktop.get("/does-not-exist").status_code == 404


def test_desktop_redirect_keeps_query_string(desktop):
    r = desktop.get("/evaluation?id=ev-123", follow_redirects=False)
    assert r.status_code in (301, 302, 307, 308)
    assert r.headers["location"].endswith("/evaluation/?id=ev-123")
    r = desktop.get("/evaluation?id=ev-123")
    assert r.status_code == 200
    assert "EVALUATION" in r.text
    r = desktop.get("/evaluation/?id=ev-456")
    assert r.status_code == 200
    assert "EVALUATION" in r.text


def test_desktop_api_routes_not_shadowed_by_static(desktop, monkeypatch):
    assert desktop.get("/settings").json()["version"] == "0.1.0"
    assert desktop.get("/service-status").json()["real_provider"] == ""
    assert desktop.get("/api/openapi.json").status_code == 200


def test_desktop_grade_mock(desktop):
    r = desktop.post(
        "/grade",
        files=_files(),
        data={"provider": "mock", "device_id": "dev-abc"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["result"]["predicted_score"] == 5.0
    assert body["metadata"]["page_count"] == 2


def test_desktop_grade_unknown_provider(desktop):
    r = desktop.post("/grade", files=_files(), data={"provider": "openai"})
    assert r.status_code == 400
    assert "غير مدعوم" in r.json()["detail"]


def test_desktop_grade_auto_without_service_is_friendly(desktop):
    r = desktop.post("/grade", files=_files(), data={"device_id": "dev-abc"})
    assert r.status_code == 400
    detail = r.json()["detail"]
    assert "Mock" in detail or "الإعدادات" in detail
