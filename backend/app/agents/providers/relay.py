"""Relay provider: sends the grading request to the owner-hosted TA-Mind relay.

The relay keeps the Gemini API key server-side and enforces daily usage limits,
so the desktop app never needs to embed or ship a key.
"""
from __future__ import annotations

import base64
import time
from pathlib import Path
from typing import Any

import httpx

from app.agents.providers.base import AIProvider
from app.core.config import settings
from app.version import __version__


def _detail_from_response(resp: httpx.Response) -> str:
    """Extract a user-facing Arabic error message from the relay JSON response."""
    try:
        data = resp.json()
    except ValueError:
        return ""
    detail = data.get("detail") if isinstance(data, dict) else None
    return detail.strip() if isinstance(detail, str) else ""


class RelayProvider(AIProvider):
    def __init__(
        self,
        device_id: str = "",
        relay_url: str | None = None,
        timeout_seconds: float | None = None,
    ) -> None:
        url = settings.relay_url if relay_url is None else relay_url
        self.relay_url = (url or "").strip().rstrip("/")
        if not self.relay_url:
            raise RuntimeError("خدمة التقييم غير مضبوطة (RELAY_URL فارغ).")
        self.device_id = (device_id or "").strip() or "unknown-device"
        self.timeout_seconds = float(
            timeout_seconds if timeout_seconds is not None else settings.relay_timeout_seconds
        )

    async def generate(
        self,
        prompt: str,
        image_paths: list[str],
        output_schema: dict[str, Any] | None = None,
    ) -> tuple[str, dict[str, Any]]:
        images = [
            {
                "mime_type": "image/png",
                "data": base64.b64encode(Path(p).read_bytes()).decode("ascii"),
            }
            for p in image_paths
        ]
        payload: dict[str, Any] = {
            "device_id": self.device_id,
            "prompt": prompt,
            "images": images,
            "app_version": __version__,
        }
        if output_schema:
            payload["output_schema"] = output_schema

        timeout = httpx.Timeout(self.timeout_seconds, connect=10.0)
        t0 = time.time()
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(f"{self.relay_url}/relay/generate", json=payload)
        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "انتهت مهلة الانتظار من خدمة التقييم. قد تكون الخدمة في وضع خمول أو التقرير كبيراً — "
                "أعد المحاولة بعد قليل أو استخدم الوضع التجريبي (Mock)."
            ) from exc
        except httpx.HTTPError as exc:
            raise RuntimeError(
                "تعذّر الاتصال بخدمة التقييم. تأكد من اتصالك بالإنترنت ثم أعد المحاولة، "
                "أو استخدم الوضع التجريبي (Mock)."
            ) from exc

        latency_ms = int((time.time() - t0) * 1000)

        if resp.status_code != 200:
            detail = _detail_from_response(resp)
            if detail:
                raise RuntimeError(detail)
            if resp.status_code == 413:
                raise RuntimeError(
                    "حجم الطلب أكبر من الحد المسموح في خدمة التقييم. جرّب تقريراً بعدد صفحات أقل."
                )
            raise RuntimeError(
                f"خدمة التقييم غير متاحة حالياً (HTTP {resp.status_code}). "
                "جرّب بعد قليل أو استخدم الوضع التجريبي (Mock)."
            )

        try:
            data = resp.json()
        except ValueError as exc:
            raise RuntimeError("ردّ غير متوقع من خدمة التقييم.") from exc
        if not isinstance(data, dict):
            raise RuntimeError("ردّ غير متوقع من خدمة التقييم.")

        raw = data.get("text")
        if not isinstance(raw, str) or not raw.strip():
            raise RuntimeError("خدمة التقييم أعادت رداً فارغاً. أعد المحاولة.")

        usage: dict[str, Any] = dict(data.get("usage") or {})
        if "latency_ms" in usage:
            usage["upstream_latency_ms"] = usage["latency_ms"]
        usage["latency_ms"] = latency_ms
        usage["via"] = "relay"
        usage.setdefault("model", "gemini")
        return raw, usage
