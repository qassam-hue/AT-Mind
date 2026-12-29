# Model Card — AT-Mind Grading Engine

## Purpose
Pre-submission evaluation of engineering lab reports (PDF + images + code) against a Lab Manual and a TA Persona. Output: structured JSON (score, breakdown, reasons, fix steps). No solutions.

## Model(s)
- Primary: (fill after benchmark) — multimodal, long context.
- Fallback: (fill).
- Selection method: 10 golden-set samples × 2-3 candidates, weighted (MAE 35%, issue quality 25%, schema compliance 15%, vision 15%, cost/time 10%).

## Inputs
- Lab Manual (PDF/text)
- Student submission (PDF pages as images + text)
- TA Persona (JSON)
- Custom rules (student text)
- Output schema (JSON)

## Outputs
- `EvaluationResult` JSON (see `docs/evaluation.schema.json`).
- No solution code/circuits. Guardrails enforce.

## Known limitations
- Vision errors on tiny screenshots/numbers.
- TA persona is student-provided and subjective.
- Arabic/English mixed text; OCR quality varies.
- DWG not supported (DXF/PDF only).
- Scores are estimates, not official grades.

## Safety
- Prompt injection defense (untrusted content delimiters).
- No PII in prompts beyond necessity.
- Guardrails: solution leak detection, evidence requirement, score clamping.
- Guardrail post-check runs on every output.

## Metrics (fill after Week 3)
- MAE: target ≤ 1.0 / 10
- Top-3 issue agreement: target ≥ 70%
- Hallucination rate: target < 5%
- Solution leak rate: 0
- Latency P95: < 90s
- Cost per eval: < $0.30
