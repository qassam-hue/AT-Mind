"""Local user config stored on the user's machine (never inside the repo or the exe).

Used for the optional personal Gemini API key saved from the Settings page.

    Windows: %APPDATA%\\AT-Mind\\config.json
    other:   ~/.at-mind/config.json
Override the folder with AT_MIND_CONFIG_DIR (tests / portable runs).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from app.core.config import settings

CONFIG_FILENAME = "config.json"

# Key loaded from the environment / .env at import time (dev runs, or env vars on a user machine).
ENV_GEMINI_API_KEY: str = settings.gemini_api_key


def config_dir() -> Path:
    override = os.environ.get("AT_MIND_CONFIG_DIR", "").strip()
    if override:
        return Path(override)
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "").strip()
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
        return base / "AT-Mind"
    return Path.home() / ".at-mind"


def config_path() -> Path:
    return config_dir() / CONFIG_FILENAME


def load_local_config() -> dict[str, Any]:
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return {}


def save_local_config(data: dict[str, Any]) -> Path:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


def _clean(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def mask_key(key: str | None) -> str | None:
    """Never expose the full key — only a masked hint like ••••ABCD."""
    value = _clean(key)
    if not value:
        return None
    return f"••••{value[-4:]}" if len(value) >= 8 else "••••"


def apply_local_config() -> None:
    """Reflect a saved local config into the running settings object.

    A non-empty saved key overrides the environment (explicit user action in the UI);
    an empty local config falls back to the environment/.env value captured at import.
    """
    data = load_local_config()
    key = _clean(data.get("gemini_api_key"))
    settings.gemini_api_key = key or ENV_GEMINI_API_KEY
