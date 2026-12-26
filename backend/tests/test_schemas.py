from app.agents.schemas import EvaluationResult, BreakdownItem


def test_score_clamp():
    r = EvaluationResult(
        predicted_score=10,
        max_score=10,
        confidence="high",
        summary_ar="ok",
        breakdown=[
            BreakdownItem(item_id="q1", title="Q1", page_refs=[1], max=3, awarded=1.5,
                         status="partial", severity="major", evidence="x", why_lost_ar="y",
                         ta_rule="z", fix_steps_ar=["fix"]),
        ],
        strengths_ar=[],
        resubmission_checklist_ar=[],
        limitations_ar=[],
    )
    assert r.predicted_score == 1.5  # auto-corrected to sum


def test_awarded_cannot_exceed_max():
    import pytest
    with pytest.raises(ValueError):
        BreakdownItem(item_id="q1", title="Q1", page_refs=[1], max=3, awarded=5,
                     status="partial", severity="major", evidence="x", why_lost_ar="y",
                     ta_rule="z", fix_steps_ar=[])
