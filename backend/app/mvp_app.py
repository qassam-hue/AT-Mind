"""Minimal MVP API server (no DB, no auth).

Run from backend/:
    uvicorn app.mvp_app:app --host 0.0.0.0 --port 8000 --reload

Endpoints:
    GET  /health
    POST /grade   (multipart: manual PDF + submission PDF + persona JSON)
    GET  /docs    (Swagger UI)
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.grade import router as grade_router

app = FastAPI(
    title="TA-Mind MVP API",
    version="0.1.0",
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
    return {"status": "ok", "service": "ta-mind-mvp"}


app.include_router(grade_router)
