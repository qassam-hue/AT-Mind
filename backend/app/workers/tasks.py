"""Background tasks for evaluation processing."""
from __future__ import annotations


def evaluate_submission_task(submission_id: str, persona_id: str | None = None, custom_rules: str = ""):
    """Entry point for RQ/Celery worker. Delegates to the async evaluation logic."""
    # In production, call the evaluation service. For MVP, the API runs it inline.
    # This task is a placeholder for moving work off the request thread.
    return {"submission_id": submission_id, "status": "queued_for_worker"}
