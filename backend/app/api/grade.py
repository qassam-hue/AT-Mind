"""MVP grading endpoint: POST /grade — no DB, no auth. Accepts 3 files and returns the evaluation JSON."""
from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.pipeline import grade_files

router = APIRouter(tags=["grade"])

MAX_MB = 25


def _save_upload(upload: UploadFile, dest: Path, allowed_suffixes: tuple[str, ...]) -> Path:
    suffix = Path(upload.filename or "").suffix.lower()
    if suffix not in allowed_suffixes:
        raise HTTPException(
            400,
            f"نوع ملف غير مدعوم: {upload.filename} (المسموح: {', '.join(allowed_suffixes)})",
        )
    data = upload.file.read()
    if len(data) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"الملف كبير جداً: {upload.filename} (الحد {MAX_MB}MB)")
    path = dest / (upload.filename or f"file{suffix}")
    path.write_bytes(data)
    return path


@router.post("/grade")
async def grade(
    manual: UploadFile = File(..., description="ملف المعيد (PDF)"),
    submission: UploadFile = File(..., description="تقرير الطالب (PDF)"),
    persona: UploadFile = File(..., description="شخصية المعيد (JSON)"),
    custom_rules: str = Form(""),
    provider: str = Form("", description="gemini | relay | mock (فارغ = تلقائي)"),
    device_id: str = Form("", description="معرّف جهاز العميل (تُستخدم لتطبيق الحدود اليومية عبر خدمة التقييم)"),
):
    """رفع 3 ملفات (ملف المعيد + تقرير الطالب + شخصية المعيد) والحصول على تقييم JSON."""
    tmp = Path(tempfile.mkdtemp(prefix="at_mind_api_"))
    try:
        manual_path = _save_upload(manual, tmp, (".pdf",))
        submission_path = _save_upload(submission, tmp, (".pdf",))
        persona_path = _save_upload(persona, tmp, (".json",))

        try:
            persona_data = json.loads(persona_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            raise HTTPException(400, f"ملف الشخصية ليس JSON صالحاً: {e}")
        if not isinstance(persona_data, dict):
            raise HTTPException(400, "ملف الشخصية يجب أن يكون JSON object")

        try:
            return await grade_files(
                manual_path=manual_path,
                submission_path=submission_path,
                persona=persona_data,
                custom_rules=custom_rules,
                provider_name=provider or None,
                device_id=device_id,
            )
        except (RuntimeError, ValueError) as e:
            raise HTTPException(400, str(e))
        except Exception as e:
            raise HTTPException(500, f"فشل التقييم: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
