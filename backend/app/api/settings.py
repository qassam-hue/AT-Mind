"""Local settings + service status endpoints (used by the desktop exe and the dev server).

- GET  /settings          → current settings (never returns the full personal key)
- PUT  /settings          → save or clear the optional personal Gemini API key
- GET  /service-status    → effective real provider + relay probe (limits / remaining quota)
"""
from __future__ import annotations

from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.core import local_config
from app.core.config import settings
from app.version import __version__

router = APIRouter(tags=["settings"])

# Free Render instances sleep after ~15 min idle and take up to ~1 min to wake up.
RELAY_PROBE_TIMEOUT_SECONDS = 90.0
KEY_MIN_LENGTH = 20
KEY_MAX_LENGTH = 200
DEFAULT_MODEL = "gemini-3.5-flash-lite"


class SettingsUpdate(BaseModel):
    gemini_api_key: str | None = None


def _env_key() -> str:
    return (local_config.ENV_GEMINI_API_KEY or "").strip()


def _local_key() -> str:
    return str(local_config.load_local_config().get("gemini_api_key") or "").strip()


def _validate_key(value: str) -> str:
    key = value.strip()
    if (
        len(key) < KEY_MIN_LENGTH
        or len(key) > KEY_MAX_LENGTH
        or any(ch.isspace() for ch in key)
        or not key.isascii()
    ):
        raise HTTPException(400, "مفتاح Gemini غير صالح — تأكد أنك نسخت المفتاح كاملاً بدون فراغات.")
    return key


def _state() -> dict[str, Any]:
    local = _local_key()
    env = _env_key()
    relay_url = settings.relay_url.strip().rstrip("/")
    personal = bool(local)
    if personal or env:
        real = "gemini"
    elif relay_url:
        real = "relay"
    else:
        real = ""
    return {
        "version": __version__,
        "ai_provider": settings.ai_provider.strip().lower(),
        "real_provider": real,
        "personal_key_saved": personal,
        "personal_key_hint": local_config.mask_key(local),
        "server_key_available": bool(env),
        "relay_configured": bool(relay_url),
        "relay_url": relay_url,
        "model": settings.ai_model_primary or DEFAULT_MODEL,
        "max_upload_mb": settings.max_upload_mb,
    }


@router.get("/settings")
def get_settings() -> dict[str, Any]:
    return _state()


@router.put("/settings")
def update_settings(body: SettingsUpdate) -> dict[str, Any]:
    if body.gemini_api_key is None:
        return _state()
    key = body.gemini_api_key.strip()
    data = local_config.load_local_config()
    if key:
        data["gemini_api_key"] = _validate_key(key)
    else:
        data.pop("gemini_api_key", None)
    local_config.save_local_config(data)
    local_config.apply_local_config()
    return _state()


async def _probe_relay(relay_url: str, device_id: str) -> tuple[dict[str, Any] | None, str | None]:
    """GET {relay_url}/relay/status — returns (payload, error_message)."""
    url = relay_url.rstrip("/") + "/relay/status"
    params = {"device_id": device_id} if device_id else None
    timeout = httpx.Timeout(RELAY_PROBE_TIMEOUT_SECONDS, connect=10.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.get(url, params=params)
    except httpx.TimeoutException:
        return None, "انتهت مهلة الاتصال بخدمة التقييم. قد تكون في وضع خمول — أعد المحاولة بعد قليل."
    except httpx.HTTPError:
        return None, "تعذّر الاتصال بخدمة التقييم. تحقق من اتصالك بالإنترنت."
    if resp.status_code != 200:
        return None, f"خدمة التقييم ردّت بخطأ (HTTP {resp.status_code})."
    try:
        payload = resp.json()
    except ValueError:
        return None, "ردّ غير متوقع من خدمة التقييم."
    if not isinstance(payload, dict):
        return None, "ردّ غير متوقع من خدمة التقييم."
    return payload, None


@router.get("/service-status")
async def service_status(
    device_id: str = Query("", max_length=128),
    probe: bool = Query(True, description="هل يفحص خدمة التقييم الوسيطة (قد يستغرق حتى دقيقة بعد خمولها)"),
) -> dict[str, Any]:
    state = _state()
    relay_payload: dict[str, Any] | None = None
    relay_error: str | None = None
    if probe and state["relay_configured"] and state["real_provider"] == "relay":
        relay_payload, relay_error = await _probe_relay(state["relay_url"], device_id.strip())
    return {**state, "relay": relay_payload, "relay_error": relay_error}
