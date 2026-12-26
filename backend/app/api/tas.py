from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models

router = APIRouter(prefix="/tas", tags=["tas"])


def _ta_dict(t):
    return {"id": t.id, "course_id": t.course_id, "name": t.name, "notes": t.notes,
            "created_at": t.created_at.isoformat() if t.created_at else None}


@router.get("")
def list_tas(course_id: str | None = None, db: Session = Depends(get_db)):
    q = db.query(models.TA)
    if course_id:
        q = q.filter(models.TA.course_id == course_id)
    return [_ta_dict(t) for t in q.all()]


@router.post("")
def create_ta(course_id: str, name: str, notes: str | None = None, db: Session = Depends(get_db)):
    t = models.TA(course_id=course_id, name=name, notes=notes)
    db.add(t)
    db.commit()
    db.refresh(t)
    return _ta_dict(t)


@router.get("/{ta_id}/personas")
def list_personas(ta_id: str, db: Session = Depends(get_db)):
    rows = db.query(models.TAPersona).filter(models.TAPersona.ta_id == ta_id).all()
    return [{"id": p.id, "ta_id": p.ta_id, "version": p.version, "persona_json": p.persona_json,
             "is_active": p.is_active,
             "created_at": p.created_at.isoformat() if p.created_at else None} for p in rows]


@router.post("/{ta_id}/personas")
def create_persona(ta_id: str, persona_json: dict, db: Session = Depends(get_db)):
    last = db.query(models.TAPersona).filter(models.TAPersona.ta_id == ta_id).order_by(models.TAPersona.version.desc()).first()
    v = (last.version + 1) if last else 1
    db.query(models.TAPersona).filter(models.TAPersona.ta_id == ta_id).update({"is_active": False})
    p = models.TAPersona(ta_id=ta_id, version=v, persona_json=persona_json, is_active=True)
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"id": p.id, "ta_id": p.ta_id, "version": p.version, "is_active": p.is_active}
