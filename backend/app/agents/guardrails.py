"""Post-processing guardrails: validate no solution leaks, clamp scores, verify evidence."""
from __future__ import annotations

import re
from typing import Any

from app.agents.schemas import EvaluationResult

# Patterns that suggest a full solution was leaked
_SOLUTION_PATTERNS = [
    re.compile(r"```[\s\S]{80,}```"),          # long code blocks
    re.compile(r"def \w+\(.*\):[\s\S]{60,}"),  # python functions with body
    re.compile(r"int main\s*\([^)]*\)\s*\{[\s\S]{60,}\}"),
]


def check_solution_leak(result: EvaluationResult) -> list[str]:
    """Return list of violations (empty if clean)."""
    violations: list[str] = []
    for item in result.breakdown:
        for step in item.fix_steps_ar:
            for pat in _SOLUTION_PATTERNS:
                if pat.search(step):
                    violations.append(f"item {item.item_id}: fix_step contains code block")
        # why_lost should not contain full corrected code
        if len(item.why_lost_ar) > 500:
            violations.append(f"item {item.item_id}: why_lost too long (possible solution)")
    return violations


def validate_evidence(result: EvaluationResult) -> list[str]:
    """Ensure every non-complete item has evidence + page_refs (or unverified)."""
    issues: list[str] = []
    for item in result.breakdown:
        if item.status in ("partial", "missing"):
            if not item.evidence or not item.page_refs:
                if item.status != "unverified":
                    issues.append(f"item {item.item_id}: missing evidence/page_refs")
    return issues


def sanitize(result: EvaluationResult) -> EvaluationResult:
    """Clamp scores and normalize. Returns same object (mutated)."""
    for item in result.breakdown:
        item.awarded = max(0.0, min(item.awarded, item.max))
        # trim overly long fix steps
        item.fix_steps_ar = [s[:400] for s in item.fix_steps_ar]
    total = sum(b.awarded for b in result.breakdown)
    result.predicted_score = round(min(total, result.max_score), 2)
    return result


def run_guardrails(result: EvaluationResult) -> tuple[EvaluationResult, list[str]]:
    result = sanitize(result)
    problems = check_solution_leak(result) + validate_evidence(result)
    return result, problems
