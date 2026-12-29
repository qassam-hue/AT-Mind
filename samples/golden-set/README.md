# Golden Set (Evaluation Benchmark)

This folder holds the reference samples used to measure AT-Mind grading quality.

## Structure
```
golden-set/
  case_01/
    manual.pdf          # Lab Manual (anonymized)
    submission.pdf      # Student report (anonymized)
    persona.json        # TA persona
    human_score.txt     # Actual TA score (if available), e.g. "7.5"
    human_notes.md      # TA's actual feedback (if available)
    expected.json       # (optional) expected top-3 issues
  case_02/
  ...
```

## Rules
- Anonymize names, student IDs, emails before committing.
- At least 3 different labs (logic, circuits, programming).
- Mix of quality levels: 1-2 weak, 2-3 medium, 1-2 strong.
- Include at least 1 scanned PDF and 1 with source files.
- Do NOT commit real student data without consent.

## Metrics
Run `backend/scripts/eval_harness.py` (to be added) to compute:
- MAE (predicted vs human score)
- Top-3 issue agreement
- Hallucination rate
- Solution leak rate
- Latency P95, cost per eval
