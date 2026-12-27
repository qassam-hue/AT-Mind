"""TA-Mind relay: a tiny FastAPI service that holds the owner's Gemini API key
server-side and enforces daily usage limits for the TA-Mind desktop app.

Endpoints:
    GET  /health
    GET  /relay/status?device_id=...
    POST /relay/generate   {device_id, prompt, images:[{mime_type, data}], output_schema?, app_version?}

Environment variables (read per request so limits can be tuned without code changes):
    GEMINI_API_KEY         owner key (secret — set it in the Render dashboard, never commit it)
    GEMINI_MODEL           default gemini-3.5-flash-lite
    DEVICE_DAILY_LIMIT     default 3   (-1 disables the cap)
    IP_DAILY_LIMIT         default 5   (-1 disables the cap)
    GLOBAL_DAILY_LIMIT     default 30  (-1 disables the cap)
    TZ_OFFSET_HOURS        default 3   (day boundary for the counters)
    MAX_IMAGES             default 12
    MAX_BODY_MB            default 45
    MAX_OUTPUT_TOKENS      default 4096
    RELAY_TEMPERATURE      default 0.1
    GEMINI_TIMEOUT_SECONDS default 105
    RELAY_DB_PATH          default <this dir>/data/relay_usage.sqlite3
"""
from __future__ import annotations

import asyncio
import base64
import binascii
import json
import logging
import os
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

SERVICE_NAME = "ta-mind-relay"
VERSION = "0.1.0"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

ALLOWED_MIME = ("image/png", "image/jpeg", "image/webp")
MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_PROMPT_CHARS = 300_000
_DEVICE_RE = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")

logger = logging.getLogger("ta_mind_relay")

app = FastAPI(
    title="TA-Mind Relay",
    version=VERSION,
    description="خدمة التقييم الوسيطة لـ TA-Mind — تحتفظ بمفتاح Gemini على الخادم وتطبّق حدوداً يومية.",
    docs_url="/docs",
    redoc_url=None,
)


# --------------------------------------------------------------------------- env helpers
def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _model() -> str:
    return os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def _gemini_configured() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def _max_images() -> int:
    return max(0, _env_int("MAX_IMAGES", 12))


def _max_body_bytes() -> int:
    return max(1, _env_int("MAX_BODY_MB", 45)) * 1024 * 1024


def _tz_offset_hours() -> int:
    return _env_int("TZ_OFFSET_HOURS", 3)


def _today() -> str:
    tz = timezone(timedelta(hours=_tz_offset_hours()))
    return datetime.now(tz).date().isoformat()


def _limits() -> dict[str, int]:
    return {
        "device_daily": _env_int("DEVICE_DAILY_LIMIT", 3),
        "ip_daily": _env_int("IP_DAILY_LIMIT", 5),
        "global_daily": _env_int("GLOBAL_DAILY_LIMIT", 30),
    }


# --------------------------------------------------------------------------- storage
_SCHEMA = """
CREATE TABLE IF NOT EXISTS device_usage (
    day TEXT NOT NULL,
    device_id TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, device_id)
);
CREATE TABLE IF NOT EXISTS ip_usage (
    day TEXT NOT NULL,
    ip TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (day, ip)
);
CREATE TABLE IF NOT EXISTS global_usage (
    day TEXT PRIMARY KEY,
    count INTEGER NOT NULL DEFAULT 0
);
"""

_LOCK = threading.Lock()


class QuotaExceeded(Exception):
    def __init__(self, detail: str, scope: str) -> None:
        super().__init__(detail)
        self.detail = detail
        self.scope = scope


def _db_path() -> Path:
    env = os.environ.get("RELAY_DB_PATH", "").strip()
    path = Path(env) if env else Path(__file__).resolve().parent / "data" / "relay_usage.sqlite3"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(_db_path(), timeout=10.0)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.executescript(_SCHEMA)
    return conn


def _scalar(conn: sqlite3.Connection, sql: str, params: tuple[Any, ...]) -> int:
    row = conn.execute(sql, params).fetchone()
    return int(row[0]) if row and row[0] is not None else 0


def _read_usage(conn: sqlite3.Connection, day: str, device_id: str, ip: str) -> dict[str, int]:
    return {
        "device": _scalar(conn, "SELECT count FROM device_usage WHERE day=? AND device_id=?", (day, device_id)),
        "ip": _scalar(conn, "SELECT count FROM ip_usage WHERE day=? AND ip=?", (day, ip)),
        "global": _scalar(conn, "SELECT count FROM global_usage WHERE day=?", (day,)),
    }


def _reserve_quota(day: str, device_id: str, ip: str) -> None:
    """Atomically check all limits and increment the counters (refunded if Gemini fails)."""
    limits = _limits()
    messages = {
        "device": (
            f"وصلت للحد اليومي للتقييم الحقيقي على هذا الجهاز ({limits['device_daily']} تقييمات). "
            "يتجدد الحد بعد منتصف الليل — أو استخدم الوضع التجريبي (Mock)."
        ),
        "ip": (
            f"وصلت شبكتك للحد اليومي للتقييم الحقيقي ({limits['ip_daily']} تقييمات). "
            "يتجدد الحد بعد منتصف الليل — أو استخدم الوضع التجريبي (Mock)."
        ),
        "global": "وصلت خدمة التقييم المجانية لحدها اليومي العام. جرّب غداً أو استخدم الوضع التجريبي (Mock).",
    }
    with _LOCK:
        conn = _connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            used = _read_usage(conn, day, device_id, ip)
            for scope, column in (("device", "device_daily"), ("ip", "ip_daily"), ("global", "global_daily")):
                limit = limits[column]
                if limit >= 0 and used[scope] >= limit:
                    conn.rollback()
                    raise QuotaExceeded(messages[scope], scope)
            conn.execute(
                "INSERT INTO device_usage(day, device_id, count) VALUES(?, ?, 1) "
                "ON CONFLICT(day, device_id) DO UPDATE SET count = count + 1",
                (day, device_id),
            )
            conn.execute(
                "INSERT INTO ip_usage(day, ip, count) VALUES(?, ?, 1) "
                "ON CONFLICT(day, ip) DO UPDATE SET count = count + 1",
                (day, ip),
            )
            conn.execute(
                "INSERT INTO global_usage(day, count) VALUES(?, 1) "
                "ON CONFLICT(day) DO UPDATE SET count = count + 1",
                (day,),
            )
            conn.commit()
        except QuotaExceeded:
            raise
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()


def _refund_quota(day: str, device_id: str, ip: str) -> None:
    """Give back a reserved unit when the upstream Gemini call failed."""
    with _LOCK:
        conn = _connect()
        try:
            conn.execute(
                "UPDATE device_usage SET count = MAX(count - 1, 0) WHERE day=? AND device_id=?",
                (day, device_id),
            )
            conn.execute(
                "UPDATE ip_usage SET count = MAX(count - 1, 0) WHERE day=? AND ip=?",
                (day, ip),
            )
            conn.execute(
                "UPDATE global_usage SET count = MAX(count - 1, 0) WHERE day=?",
                (day,),
            )
            conn.commit()
        finally:
            conn.close()


def _remaining(limit: int, used: int) -> int | None:
    if limit < 0:
        return None
    return max(limit - used, 0)


def _status_payload(device_id: str, ip: str) -> dict[str, Any]:
    day = _today()
    limits = _limits()
    with _LOCK:
        conn = _connect()
        try:
            global_used = _scalar(conn, "SELECT count FROM global_usage WHERE day=?", (day,))
            device_used = (
                _scalar(conn, "SELECT count FROM device_usage WHERE day=? AND device_id=?", (day, device_id))
                if device_id
                else None
            )
            ip_used = (
                _scalar(conn, "SELECT count FROM ip_usage WHERE day=? AND ip=?", (day, ip)) if device_id else None
            )
        finally:
            conn.close()

    usage: dict[str, Any] = {
        "device_used": device_used,
        "device_remaining": _remaining(limits["device_daily"], device_used) if device_used is not None else None,
        "ip_used": ip_used,
        "ip_remaining": _remaining(limits["ip_daily"], ip_used) if ip_used is not None else None,
        "global_used": global_used,
        "global_remaining": _remaining(limits["global_daily"], global_used),
    }
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "version": VERSION,
        "gemini_configured": _gemini_configured(),
        "model": _model(),
        "day": day,
        "tz_offset_hours": _tz_offset_hours(),
        "limits": limits,
        "usage": usage,
    }


# --------------------------------------------------------------------------- helpers
def _client_ip(request: Request) -> str:
    """Client IP as seen by the Render proxy (last X-Forwarded-For entry), fallback to socket peer."""
    xff = request.headers.get("x-forwarded-for", "")
    if xff:
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if parts:
            return parts[-1][:64]
    return request.client.host if request.client else "unknown"


async def _read_limited_body(request: Request) -> bytes:
    max_bytes = _max_body_bytes()
    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(
                413,
                f"حجم الطلب أكبر من الحد المسموح ({_max_body_bytes() // (1024 * 1024)} ميغابايت). "
                "جرّب تقريراً بعدد صفحات أقل.",
            )
        chunks.append(chunk)
    return b"".join(chunks)


def _parse_request(raw: bytes) -> tuple[str, str, list[tuple[bytes, str]], dict[str, Any] | None]:
    """Validate the JSON payload → (device_id, prompt, images[(bytes, mime)], output_schema)."""
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(400, "طلب غير صالح: JSON غير مقروء.")
    if not isinstance(payload, dict):
        raise HTTPException(400, "طلب غير صالح: يجب أن يكون JSON object.")

    device_id = payload.get("device_id")
    if not isinstance(device_id, str) or not _DEVICE_RE.match(device_id.strip()):
        raise HTTPException(400, "معرّف الجهاز (device_id) مفقود أو غير صالح.")
    device_id = device_id.strip()

    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise HTTPException(400, "نص التقييم (prompt) مفقود.")
    if len(prompt) > MAX_PROMPT_CHARS:
        raise HTTPException(413, "نص التقييم أكبر من الحد المسموح.")

    raw_images = payload.get("images")
    if raw_images is None:
        raw_images = []
    if not isinstance(raw_images, list):
        raise HTTPException(400, "حقل الصور (images) غير صالح.")
    if len(raw_images) > _max_images():
        raise HTTPException(
            413,
            f"عدد الصور أكبر من الحد المسموح ({_max_images()} صفحة). قلّل عدد صفحات تقرير الطالب.",
        )

    images: list[tuple[bytes, str]] = []
    for idx, item in enumerate(raw_images, start=1):
        if not isinstance(item, dict):
            raise HTTPException(400, f"الصورة رقم {idx} غير صالحة.")
        mime = item.get("mime_type", "image/png")
        if mime not in ALLOWED_MIME:
            raise HTTPException(400, f"نوع صورة غير مدعوم: {mime}")
        data = item.get("data")
        if not isinstance(data, str) or not data:
            raise HTTPException(400, f"بيانات الصورة رقم {idx} مفقودة.")
        try:
            decoded = base64.b64decode(data, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(400, f"بيانات الصورة رقم {idx} ليست Base64 صالحاً.")
        if not decoded:
            raise HTTPException(400, f"الصورة رقم {idx} فارغة.")
        if len(decoded) > MAX_IMAGE_BYTES:
            raise HTTPException(413, f"الصورة رقم {idx} أكبر من الحد المسموح (12 ميغابايت).")
        images.append((decoded, mime))

    output_schema = payload.get("output_schema")
    if output_schema is not None and not isinstance(output_schema, dict):
        raise HTTPException(400, "حقل مخطط الإخراج (output_schema) غير صالح.")

    return device_id, prompt, images, output_schema


# --------------------------------------------------------------------------- Gemini
class RelayNotConfigured(Exception):
    pass


class RelayUpstreamError(Exception):
    def __init__(self, detail: str, status_code: int = 502) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


async def _call_gemini(
    prompt: str,
    images: list[tuple[bytes, str]],
    output_schema: dict[str, Any] | None,
) -> tuple[str, dict[str, Any]]:
    """Call Gemini with the owner's key (lazy import so tests can monkeypatch this function)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RelayNotConfigured()

    from google import genai
    from google.genai import types

    model = _model()
    client = genai.Client(api_key=api_key)
    contents: list[Any] = [prompt]
    for data, mime in images:
        contents.append(types.Part.from_bytes(data=data, mime_type=mime))

    config = types.GenerateContentConfig(
        temperature=_env_float("RELAY_TEMPERATURE", 0.1),
        max_output_tokens=_env_int("MAX_OUTPUT_TOKENS", 4096),
        response_mime_type="application/json",
    )
    if output_schema:
        config.response_json_schema = output_schema

    timeout = float(_env_int("GEMINI_TIMEOUT_SECONDS", 105))
    t0 = time.time()
    try:
        resp = await asyncio.wait_for(
            client.aio.models.generate_content(model=model, contents=contents, config=config),
            timeout=timeout,
        )
    except asyncio.TimeoutError as exc:
        raise RelayUpstreamError(
            "مزوّد الذكاء الاصطناعي تأخر في الرد. أعد المحاولة بعد قليل — لن يُحتسب هذا الطلب من حصتك.",
            504,
        ) from exc

    latency_ms = int((time.time() - t0) * 1000)
    raw = resp.text or ""
    um = getattr(resp, "usage_metadata", None)
    usage = {
        "model": model,
        "latency_ms": latency_ms,
        "prompt_tokens": getattr(um, "prompt_token_count", None) if um else None,
        "output_tokens": getattr(um, "candidates_token_count", None) if um else None,
    }
    if not raw.strip():
        raise RelayUpstreamError(
            "مزوّد الذكاء الاصطناعي أعاد رداً فارغاً. أعد المحاولة — لن يُحتسب هذا الطلب من حصتك.",
            502,
        )
    return raw, usage


# --------------------------------------------------------------------------- routes
@app.get("/")
def root() -> dict[str, Any]:
    return {
        "service": SERVICE_NAME,
        "version": VERSION,
        "endpoints": ["/health", "/relay/status?device_id=...", "POST /relay/generate", "/docs"],
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE_NAME, "version": VERSION}


@app.get("/relay/status")
def relay_status(request: Request, device_id: str = "") -> dict[str, Any]:
    device = device_id.strip()
    if device and not _DEVICE_RE.match(device):
        device = ""
    return _status_payload(device, _client_ip(request))


@app.post("/relay/generate")
async def relay_generate(request: Request) -> JSONResponse:
    from fastapi import HTTPException as _HTTPException

    try:
        raw = await _read_limited_body(request)
        device_id, prompt, images, output_schema = _parse_request(raw)
    except _HTTPException as exc:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    if not _gemini_configured():
        return JSONResponse(
            status_code=503,
            content={
                "detail": "خدمة التقييم غير مهيأة حالياً (المفتاح غير مضبوط على الخادم). "
                "استخدم الوضع التجريبي (Mock) أو حاول لاحقاً."
            },
        )

    ip = _client_ip(request)
    day = _today()
    try:
        _reserve_quota(day, device_id, ip)
    except QuotaExceeded as exc:
        logger.info("quota exceeded scope=%s", exc.scope)
        return JSONResponse(
            status_code=429,
            content={"detail": exc.detail, "scope": exc.scope},
            headers={"Retry-After": "3600"},
        )

    try:
        text, usage = await _call_gemini(prompt, images, output_schema)
    except RelayNotConfigured:
        _refund_quota(day, device_id, ip)
        return JSONResponse(
            status_code=503,
            content={"detail": "خدمة التقييم غير مهيأة حالياً (المفتاح غير مضبوط على الخادم)."},
        )
    except RelayUpstreamError as exc:
        _refund_quota(day, device_id, ip)
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    except Exception as exc:  # noqa: BLE001 - upstream SDK raises many error types
        _refund_quota(day, device_id, ip)
        code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
        logger.warning("gemini call failed: %s (code=%s)", type(exc).__name__, code)
        if code == 429:
            return JSONResponse(
                status_code=503,
                content={
                    "detail": "خدمة Gemini مشغولة حالياً (حد مؤقت). أعد المحاولة بعد قليل — لن يُحتسب هذا الطلب من حصتك."
                },
            )
        return JSONResponse(
            status_code=502,
            content={
                "detail": "تعذّر إكمال التقييم من مزوّد الذكاء الاصطناعي. أعد المحاولة بعد قليل — لن يُحتسب هذا الطلب من حصتك."
            },
        )

    return JSONResponse(status_code=200, content={"text": text, "usage": usage, "day": day})
