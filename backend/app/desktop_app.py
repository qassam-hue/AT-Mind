"""FastAPI application for the TA-Mind desktop exe.

Serves:
    GET  /health                 → liveness + service name (used for single-instance detection)
    POST /grade                  → grading pipeline (mock / relay / personal Gemini key)
    GET  /settings, PUT /settings, GET /service-status
    /api/docs                    → Swagger UI for the API
    /                            → static Next.js export (frontend/out)
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.grade import router as grade_router
from app.api.settings import router as settings_router
from app.core.local_config import apply_local_config
from app.version import __version__

SERVICE_NAME = "ta-mind-desktop"


def create_desktop_app(web_dir: str | Path) -> FastAPI:
    """Build the desktop API app and mount the static UI at the root (must be last)."""
    web = Path(web_dir)
    if not (web / "index.html").is_file():
        raise RuntimeError(
            f"مجلد الواجهة غير موجود أو فارغ: {web} — شغّل أولاً: cd frontend && npm run build"
        )

    apply_local_config()

    app = FastAPI(
        title="TA-Mind Desktop API",
        version=__version__,
        description="محرك تقييم تقارير المعامل — تطبيق سطح المكتب المحلي.",
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.include_router(grade_router)
    app.include_router(settings_router)

    @app.get("/health", include_in_schema=False)
    def health() -> dict[str, str]:
        return {"status": "ok", "service": SERVICE_NAME, "version": __version__}

    # Mounted last so /health, /grade, /settings and /service-status keep priority.
    app.mount("/", StaticFiles(directory=str(web), html=True), name="web")
    return app
