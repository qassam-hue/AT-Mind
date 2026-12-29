"""Minimal MVP API server (no DB, no auth).

Run from backend/:
    uvicorn app.mvp_app:app --host 0.0.0.0 --port 8000 --reload

Endpoints:
    GET  /health
    POST /grade   (multipart: manual PDF + submission PDF + persona JSON)
    GET  /settings, PUT /settings, GET /service-status
    GET  /docs    (Swagger UI)
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.grade import router as grade_router
from app.api.settings import router as settings_router
from app.core.local_config import apply_local_config
from app.version import __version__

apply_local_config()

app = FastAPI(
    title="AT-Mind MVP API",
    version=__version__,
    description="محرك تقييم تقارير المعامل — نسخة MVP بدون قاعدة بيانات.",
)

# Dev only: allow any origin so the frontend can call the API locally.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "at-mind-mvp", "version": __version__}


app.include_router(grade_router)
app.include_router(settings_router)
