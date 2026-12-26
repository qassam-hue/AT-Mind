from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("")
def list_courses(db: Session = Depends(get_db)):
    rows = db.query(models.Course).all()
    return [{"id": c.id, "code": c.code, "title": c.title, "university": c.university,
             "created_at": c.created_at.isoformat() if c.created_at else None} for c in rows]


@router.post("")
def create_course(title: str, code: str | None = None, university: str | None = None, db: Session = Depends(get_db)):
    c = models.Course(title=title, code=code, university=university)
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "code": c.code, "title": c.title, "university": c.university}
