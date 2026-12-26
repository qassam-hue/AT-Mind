"""Pydantic schemas for evaluation output and TA persona."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, model_validator


class BreakdownItem(BaseModel):
    item_id: str
    title: str
    page_refs: list[int] = Field(default_factory=list)
    max: float = Field(ge=0)
    awarded: float = Field(ge=0)
    status: Literal["complete", "partial", "missing", "unverified"]
    severity: Literal["minor", "major", "critical"]
    evidence: str
    why_lost_ar: str
    ta_rule: str
    fix_steps_ar: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def awarded_le_max(self):
        if self.awarded > self.max:
            raise ValueError("awarded cannot exceed max")
        return self


class EvaluationResult(BaseModel):
    schema_version: str = "1.0"
    predicted_score: float = Field(ge=0)
    max_score: float = Field(ge=0)
    confidence: Literal["low", "medium", "high"]
    summary_ar: str
    breakdown: list[BreakdownItem]
    strengths_ar: list[str] = Field(default_factory=list)
    resubmission_checklist_ar: list[str] = Field(default_factory=list)
    limitations_ar: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def scores_consistent(self):
        total = sum(b.awarded for b in self.breakdown)
        if self.breakdown and abs(total - self.predicted_score) > 0.05:
            # auto-correct to sum of items
            self.predicted_score = round(total, 2)
        if self.predicted_score > self.max_score:
            self.predicted_score = self.max_score
        return self


class TAPersona(BaseModel):
    ta_id: str
    name: str
    course: str
    strictness: float = Field(ge=0, le=1, default=0.7)
    weights: dict[str, float] = Field(default_factory=dict)
    required_elements: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    preferences: dict[str, str] = Field(default_factory=dict)
