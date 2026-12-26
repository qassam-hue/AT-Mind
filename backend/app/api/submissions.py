import hashlib
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.services.ingestion import file_hash
from app.core.config import settings

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("")
async def create_submission(
    user_id: str = Form(...),
    course_id: str | None = Form(None),
    ta_id: str | None = Form(None),
    report: UploadFile = File(...),
    manual: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    sub = models.Submission(user_id=user_id, course_id=course_id, ta_id=ta_id, status="queued")
    db.add(sub)
    db.commit()
    db.refresh(sub)

    import os, tempfile
    upload_dir = Path(tempfile.gettempdir()) / "ta_mind" / sub.id
    upload_dir.mkdir(parents=True, exist_ok=True)

    def save(upload: UploadFile, kind: str):
        content = upload.file.read()
        path = upload_dir / upload.filename
        path.write_bytes(content)
        f = models.SubmissionFile(
            submission_id=sub.id,
            kind=kind,
            filename=upload.filename,
            mime=upload.content_type,
            size=len(content),
            storage_path=str(path),
            sha256=hashlib.sha256(content).hexdigest(),
        )
        db.add(f)

    save(report, "report")
    if manual:
        save(manual, "manual")
    db.commit()
    return {"submission_id": sub.id, "status": sub.status}


@router.get("/{submission_id}")
def get_submission(submission_id: str, db: Session = Depends(get_db)):
    sub = db.query(models.Submission).filter(models.Submission.id == submission_id).first()
    if not sub:
        from fastapi import HTTPException
        raise HTTPException(404, "not found")
    files = db.query(models.SubmissionFile).filter(models.SubmissionFile.submission_id == submission_id).all()
    return {
        "id": sub.id,
        "user_id": sub.user_id,
        "course_id": sub.course_id,
        "ta_id": sub.ta_id,
        "status": sub.status,
        "manual_hash": sub.manual_hash,
        "parent_submission_id": sub.parent_submission_id,
        "created_at": sub.created_at.isoformat() if sub.created_at else None,
        "files": [{"id": f.id, "kind": f.kind, "filename": f.filename, "mime": f.mime,
                   "size": f.size, "sha256": f.sha256} for f in files],
    }
