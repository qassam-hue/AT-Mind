"""Core grading orchestration: ingestion -> prompt -> AI -> guardrails -> persist."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.agents.guardrails import run_guardrails
from app.agents.prompt_builder import build_prompt
from app.agents.schemas import EvaluationResult
from app.core.config import settings
from app.db import models
from app.services.ingestion import ingest_pdf, pack_to_dict
from app.services.parsers import parse_attachment


def _provider():
    if settings.ai_provider == "gemini":
        from app.agents.providers.gemini import GeminiProvider
        return GeminiProvider()
    raise RuntimeError(f"unsupported provider: {settings.ai_provider}")


async def run_evaluation(
    db: Session,
    submission: models.Submission,
    persona: dict[str, Any],
    custom_rules: str = "",
) -> models.Evaluation:
    report_file = next((f for f in submission.files if f.kind == "report"), None)
    manual_file = next((f for f in submission.files if f.kind == "manual"), None)
    if not report_file:
        raise ValueError("no report file")

    submission.status = "processing"
    db.commit()

    eval_row = models.Evaluation(
        submission_id=submission.id,
        status="processing",
        model=settings.ai_model_primary,
        prompt_version="grading-v0",
    )
    db.add(eval_row)
    db.commit()
    db.refresh(eval_row)

    t0 = time.time()
    try:
        out_dir = Path("/tmp") / "ta_mind" / submission.id
        pack = ingest_pdf(report_file.storage_path, out_dir, dpi=settings.pdf_dpi)
        evidence = pack_to_dict(pack)

        for f in submission.files:
            if f.kind == "source":
                try:
                    parsed = parse_attachment(f.storage_path)
                    evidence["attachments"].append({"name": f.filename, "kind": "source", "summary": parsed.get("summary", "")})
                except Exception:
                    pass

        manual_summary = "Lab manual provided." if manual_file else "No manual provided."
        manual_requirements = ["(extract requirements from manual in production)"]

        schema = {"type": "object", "properties": {"predicted_score": {"type": "number"}}}

        prompt, image_paths = build_prompt(
            manual_summary=manual_summary,
            manual_requirements=manual_requirements,
            persona=persona,
            custom_rules=custom_rules,
            evidence_pack=evidence,
            output_schema=schema,
        )

        provider = _provider()
        raw, usage = await provider.generate(prompt, image_paths)

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            m = re.search(r"\{[\s\S]*\}", raw)
            data = json.loads(m.group(0)) if m else {}

        result = EvaluationResult(**data)
        result, problems = run_guardrails(result)

        eval_row.predicted_score = result.predicted_score
        eval_row.max_score = result.max_score
        eval_row.confidence = result.confidence
        eval_row.result_json = result.model_dump()
        eval_row.raw_response = raw
        eval_row.latency_ms = int((time.time() - t0) * 1000)
        eval_row.status = "completed"
        db.commit()

        for b in result.breakdown:
            db.add(models.EvaluationItem(
                evaluation_id=eval_row.id,
                item_id=b.item_id,
                title=b.title,
                page_refs=b.page_refs,
                max_score=b.max,
                awarded=b.awarded,
                status=b.status,
                severity=b.severity,
                evidence=b.evidence,
                why_lost=b.why_lost_ar,
                ta_rule=b.ta_rule,
                fix_steps=b.fix_steps_ar,
            ))
        db.commit()

        submission.status = "completed"
        db.commit()
        eval_row._problems = problems  # type: ignore
        return eval_row
    except Exception as e:
        eval_row.status = "failed"
        eval_row.raw_response = str(e)
        db.commit()
        submission.status = "failed"
        db.commit()
        raise
