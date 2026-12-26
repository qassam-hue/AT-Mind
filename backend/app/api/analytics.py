from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    total_evals = db.query(models.Evaluation).count()
    completed = db.query(models.Evaluation).filter(models.Evaluation.status == "completed").count()
    avg_score = 0.0
    rows = db.query(models.Evaluation).filter(models.Evaluation.predicted_score.isnot(None)).all()
    if rows:
        avg_score = sum(r.predicted_score or 0 for r in rows) / len(rows)
    # most common issue titles
    from sqlalchemy import func
    top_issues = (
        db.query(models.EvaluationItem.title, func.count(models.EvaluationItem.id))
        .group_by(models.EvaluationItem.title)
        .order_by(func.count(models.EvaluationItem.id).desc())
        .limit(10)
        .all()
    )
    return {
        "total_evaluations": total_evals,
        "completed": completed,
        "average_predicted_score": round(avg_score, 2),
        "top_issues": [{"title": t, "count": c} for t, c in top_issues],
    }
