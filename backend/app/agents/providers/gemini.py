"""Gemini provider adapter (multimodal) using the google-genai SDK."""
from __future__ import annotations

import time
from pathlib import Path
from typing import Any

from app.agents.providers.base import AIProvider
from app.core.config import settings


class GeminiProvider(AIProvider):
    def __init__(self, model: str | None = None):
        from google import genai

        if not settings.gemini_api_key:
            raise RuntimeError("GEMINI_API_KEY فارغ — عبّئه في .env أو استخدم --provider mock")
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model_name = model or settings.ai_model_primary or "gemini-3.5-flash-lite"

    async def generate(self, prompt: str, image_paths: list[str], output_schema: dict[str, Any] | None = None):
        from google.genai import types

        contents: list[Any] = [prompt]
        for p in image_paths:
            data = Path(p).read_bytes()
            contents.append(types.Part.from_bytes(data=data, mime_type="image/png"))

        config = types.GenerateContentConfig(
            temperature=settings.ai_temperature,
            max_output_tokens=settings.ai_max_output_tokens,
            response_mime_type="application/json",
        )
        if output_schema:
            config.response_json_schema = output_schema

        t0 = time.time()
        resp = await self.client.aio.models.generate_content(
            model=self.model_name,
            contents=contents,
            config=config,
        )
        latency_ms = int((time.time() - t0) * 1000)
        raw = resp.text or ""
        um = getattr(resp, "usage_metadata", None)
        usage = {
            "model": self.model_name,
            "latency_ms": latency_ms,
            "prompt_tokens": getattr(um, "prompt_token_count", None) if um else None,
            "output_tokens": getattr(um, "candidates_token_count", None) if um else None,
        }
        return raw, usage
