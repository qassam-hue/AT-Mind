from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.services.grading import run_evaluation

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.post("")
async def create_evaluation(
    submission_id: str,
    persona_id: str | None = None,
    custom_rules: str = "",
    db: Session = Depends(get_db),
):
    sub = db.query(models.Submission).filter(models.Submission.id == submission_id).first()
    if not sub:
        raise HTTPException(404, "submission not found")

    persona = {}
    persona_row = None
    if persona_id:
        persona_row = db.query(models.TAPersona).filter(models.TAPersona.id == persona_id).first()
    elif sub.ta_id:
        persona_row = (
            db.query(models.TAPersona)
            .filter(models.TAPersona.ta_id == sub.ta_id, models.TAPersona.is_active.is_(True))
            .first()
        )
    if persona_row:
        persona = persona_row.persona_json

    try:
        eval_row = await run_evaluation(db, sub, persona, custom_rules)
        problems = getattr(eval_row, "_problems", [])
        return {
            "evaluation_id": eval_row.id,
            "status": eval_row.status,
            "predicted_score": eval_row.predicted_score,
            "max_score": eval_row.max_score,
            "problems": problems,
        }
    except Exception as e:
        raise HTTPException(500, f"evaluation failed: {e}")


@router.get("/{evaluation_id}")
def get_evaluation(evaluation_id: str, db: Session = Depends(get_db)):
    ev = db.query(models.Evaluation).filter(models.Evaluation.id == evaluation_id).first()
    if not ev:
        raise HTTPException(404, "not found")
    items = db.query(models.EvaluationItem).filter(models.EvaluationItem.evaluation_id == evaluation_id).all()
    return {
        "id": ev.id,
        "submission_id": ev.submission_id,
        "status": ev.status,
        "predicted_score": ev.predicted_score,
        "max_score": ev.max_score,
        "confidence": ev.confidence,
        "model": ev.model,
        "prompt_version": ev.prompt_version,
        "latency_ms": ev.latency_ms,
        "result": ev.result_json,
        "items": [
            {
                "id": it.id,
                "item_id": it.item_id,
                "title": it.title,
                "page_refs": it.page_refs,
                "max": it.max_score,
                "awarded": it.awarded,
                "status": it.status,
                "severity": it.severity,
                "evidence": it.evidence,
                "why_lost_ar": it.why_lost,
                "ta_rule": it.ta_rule,
                "fix_steps_ar": it.fix_steps,
            }
            for it in items
        ],
        "created_at": ev.created_at.isoformat() if ev.created_at else None,
    }


@router.get("")
def list_evaluations(course_id: str | None = None, limit: int = 50, db: Session = Depends(get_db)):
    q = db.query(models.Evaluation)
    if course_id:
        q = q.join(models.Submission).filter(models.Submission.course_id == course_id)
    rows = q.order_by(models.Evaluation.created_at.desc()).limit(limit).all()
    return [
        {
            "id": e.id,
            "submission_id": e.submission_id,
            "status": e.status,
            "predicted_score": e.predicted_score,
            "max_score": e.max_score,
            "confidence": e.confidence,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in rows
    ]


@router.post("/{evaluation_id}/resubmit")
def resubmit(evaluation_id: str, new_submission_id: str, db: Session = Depends(get_db)):
    old = db.query(models.Evaluation).filter(models.Evaluation.id == evaluation_id).first()
    if not old:
        raise HTTPException(404, "evaluation not found")
    new_sub = db.query(models.Submission).filter(models.Submission.id == new_submission_id).first()
    if new_sub:
        new_sub.parent_submission_id = old.submission_id
        db.commit()
    return {"old_evaluation_id": evaluation_id, "new_submission_id": new_submission_id,
            "message": "re-evaluate via POST /evaluations"}
