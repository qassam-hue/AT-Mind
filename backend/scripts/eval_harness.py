"""Eval harness: run grading on golden set and compute metrics."""
from __future__ import annotations

import argparse
import asyncio
import json
import statistics
from pathlib import Path

sys_path = None
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.agents.schemas import EvaluationResult
from app.services.ingestion import ingest_pdf, pack_to_dict
from app.agents.prompt_builder import build_prompt
from app.agents.guardrails import run_guardrails
from app.core.config import settings


def _provider():
    if settings.ai_provider == "gemini":
        from app.agents.providers.gemini import GeminiProvider
        return GeminiProvider()
    raise RuntimeError(settings.ai_provider)


async def run_one(case_dir: Path) -> dict:
    manual = case_dir / "manual.pdf"
    submission = case_dir / "submission.pdf"
    persona = json.loads((case_dir / "persona.json").read_text(encoding="utf-8"))
    human_score = None
    hs = case_dir / "human_score.txt"
    if hs.exists():
        try:
            human_score = float(hs.read_text().strip())
        except ValueError:
            pass

    import tempfile
    out_dir = Path(tempfile.mkdtemp(prefix="ta_eval_"))
    pack = ingest_pdf(submission, out_dir, dpi=settings.pdf_dpi)
    evidence = pack_to_dict(pack)

    prompt, images = build_prompt(
        manual_summary=f"Lab manual: {manual.name}",
        manual_requirements=["(extract in production)"],
        persona=persona,
        custom_rules="",
        evidence_pack=evidence,
        output_schema={"type": "object"},
    )

    provider = _provider()
    raw, usage = await provider.generate(prompt, images)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        import re
        m = re.search(r"\{[\s\S]*\}", raw)
        data = json.loads(m.group(0)) if m else {}

    result = EvaluationResult(**data)
    result, problems = run_guardrails(result)

    return {
        "case": case_dir.name,
        "predicted": result.predicted_score,
        "human": human_score,
        "mae": abs(result.predicted_score - human_score) if human_score is not None else None,
        "problems": problems,
        "latency_ms": usage.get("latency_ms"),
    }


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default="samples/golden-set")
    args = ap.parse_args()

    cases = [d for d in Path(args.cases).iterdir() if d.is_dir() and (d / "submission.pdf").exists()]
    results = []
    for c in cases:
        print(f"Running {c.name}...")
        try:
            r = await run_one(c)
            results.append(r)
            print(f"  predicted={r['predicted']} human={r['human']} mae={r['mae']} problems={r['problems']}")
        except Exception as e:
            print(f"  ERROR: {e}")

    maes = [r["mae"] for r in results if r["mae"] is not None]
    if maes:
        print(f"\nMAE (mean): {statistics.mean(maes):.2f}  (n={len(maes)})")
    leaks = sum(1 for r in results if any("solution" in p or "code block" in p for p in r["problems"]))
    print(f"Solution-leak cases: {leaks}")
    print(f"Total cases: {len(results)}")


if __name__ == "__main__":
    asyncio.run(main())
