"""Shared grading pipeline used by the CLI (scripts/grade.py) and the API (POST /grade)."""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from app.agents.guardrails import run_guardrails
from app.agents.prompt_builder import build_prompt
from app.agents.schemas import EvaluationResult
from app.core.config import settings
from app.services.ingestion import ingest_pdf, pack_to_dict
from app.services.parsers import parse_attachment

if getattr(sys, "frozen", False):
    # PyInstaller onefile: bundled data files (docs/, web/) live in sys._MEIPASS.
    ROOT_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
else:
    ROOT_DIR = Path(__file__).resolve().parents[3]

PROVIDERS = ("gemini", "relay", "mock")


def _auto_provider() -> str:
    """Pick the real provider: personal/env Gemini key first, then the relay service."""
    if settings.gemini_api_key.strip():
        return "gemini"
    if settings.relay_url.strip():
        return "relay"
    raise RuntimeError(
        "لا توجد خدمة تقييم حقيقية مفعّلة حالياً — استخدم الوضع التجريبي (Mock) "
        "أو اضبط الخدمة من صفحة الإعدادات."
    )


def get_provider(name: str | None = None, device_id: str = ""):
    requested = (name or "").strip().lower()
    if not requested:
        requested = (settings.ai_provider or "").strip().lower()
    if not requested:
        requested = _auto_provider()

    if requested == "mock":
        from app.agents.providers.mock import MockProvider

        return MockProvider()
    if requested == "gemini":
        if not settings.gemini_api_key.strip():
            raise RuntimeError("GEMINI_API_KEY فارغ. عبّئه في الإعدادات أو استخدم الوضع التجريبي (Mock).")
        from app.agents.providers.gemini import GeminiProvider

        return GeminiProvider()
    if requested == "relay":
        if not settings.relay_url.strip():
            raise RuntimeError(
                "خدمة التقييم غير مضبوطة (RELAY_URL فارغ). استخدم الوضع التجريبي (Mock) أو اضبط الخدمة."
            )
        from app.agents.providers.relay import RelayProvider

        return RelayProvider(device_id=device_id)
    raise ValueError(f"مزوّد غير مدعوم: {requested} (المتاح: gemini, relay, mock)")


def load_output_schema() -> dict:
    path = ROOT_DIR / "docs" / "evaluation.schema.json"
    if path.exists():
        schema = json.loads(path.read_text(encoding="utf-8"))
        schema.pop("$schema", None)
        schema.pop("title", None)
        return schema
    return {"type": "object"}


def manual_context(manual_path: str | Path, out_dir: Path) -> tuple[str, dict]:
    """Read the lab manual: text of its pages (first 6000 chars) + metadata."""
    pack = ingest_pdf(manual_path, out_dir / "manual", dpi=72)
    text = "\n".join(f"--- Page {p.page} ---\n{p.text}" for p in pack.pages if p.text)
    summary = text[:6000] if text else f"Lab manual (scanned, no text): {Path(manual_path).name}"
    return summary, pack.metadata


def parse_model_json(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{[\s\S]*\}", raw)
        if not m:
            raise ValueError("الموديل لم يُرجع JSON صالحاً.")
        return json.loads(m.group(0))


async def grade_files(
    manual_path: str | Path,
    submission_path: str | Path,
    persona: dict[str, Any],
    custom_rules: str = "",
    provider_name: str | None = None,
    attachments_dir: str | Path | None = None,
    device_id: str = "",
) -> dict[str, Any]:
    """Run the full grading pipeline on the 3 inputs and return the output payload."""
    out_dir = Path(tempfile.mkdtemp(prefix="ta_mind_"))
    pack = ingest_pdf(submission_path, out_dir, dpi=settings.pdf_dpi)
    evidence = pack_to_dict(pack)

    manual_summary, manual_meta = manual_context(manual_path, out_dir)
    evidence["metadata"]["manual_pages"] = manual_meta.get("page_count", 0)
    evidence["metadata"]["manual_scanned"] = manual_meta.get("scanned", False)

    manual_requirements = list(persona.get("required_elements", []))

    if attachments_dir:
        for p in Path(attachments_dir).iterdir():
            if p.is_file():
                try:
                    summary = parse_attachment(p).get("summary", "")
                except Exception as e:
                    summary = f"parse error: {e}"
                evidence["attachments"].append(
                    {"name": p.name, "kind": "source", "summary": summary}
                )

    prompt, image_paths = build_prompt(
        manual_summary=manual_summary,
        manual_requirements=manual_requirements,
        persona=persona,
        custom_rules=custom_rules,
        evidence_pack=evidence,
        output_schema=load_output_schema(),
    )

    provider = get_provider(provider_name, device_id=device_id)
    raw, usage = await provider.generate(prompt, image_paths)

    data = parse_model_json(raw)
    result = EvaluationResult(**data)
    result, problems = run_guardrails(result)

    return {
        "result": result.model_dump(),
        "guardrail_problems": problems,
        "usage": usage,
        "metadata": evidence.get("metadata", {}),
    }
