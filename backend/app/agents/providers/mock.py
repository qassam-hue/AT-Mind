"""Mock provider: deterministic fake grading so the CLI can run without an API key."""
from __future__ import annotations

import json
import re
from typing import Any

from app.agents.providers.base import AIProvider


def _extract_pages(prompt: str) -> list[tuple[int, str]]:
    """Pull (page_number, text) pairs from the [STUDENT PAGES] block of the prompt."""
    pages: list[tuple[int, str]] = []
    block = prompt.split("[STUDENT PAGES]", 1)[-1].split("[ATTACHMENTS]", 1)[0]
    for m in re.finditer(r"--- Page (\d+) ---\n([\s\S]*?)(?=\n--- Page \d+ ---|\Z)", block):
        num = int(m.group(1))
        text = m.group(2).split("(image:", 1)[0].strip()
        pages.append((num, text))
    return pages


class MockProvider(AIProvider):
    """Returns a fixed-shape evaluation (partial marks, evidence from the real page text)."""

    async def generate(self, prompt: str, image_paths: list[str], output_schema: dict[str, Any] | None = None):
        pages = _extract_pages(prompt)
        first_page = pages[0][0] if pages else 1
        first_text = pages[0][1] if pages else ""
        evidence = (first_text[:120] or "(لا يوجد نص مستخرج — الصفحة قد تكون صورة)").replace("\n", " ")

        result = {
            "schema_version": "1.0",
            "predicted_score": 5.0,
            "max_score": 10.0,
            "confidence": "low",
            "summary_ar": "(وضع تجريبي/Mock) هذا تقييم وهمي لاختبار خط الأنابيب فقط — ليس تقييماً حقيقياً.",
            "breakdown": [
                {
                    "item_id": "mock_1",
                    "title": "وجود المخطط مع الأرضي GND",
                    "page_refs": [first_page],
                    "max": 3.0,
                    "awarded": 2.0,
                    "status": "partial",
                    "severity": "major",
                    "evidence": evidence,
                    "why_lost_ar": "(Mock) لم يظهر رمز الأرضي GND في المخطط.",
                    "ta_rule": "وجود الأرضي GND في كل دائرة",
                    "fix_steps_ar": [
                        "أضف رمز الأرضي GND لكل دائرة قبل أخذ لقطة الشاشة.",
                        "تأكد أن الخلفية بيضاء والرموز واضحة.",
                    ],
                },
                {
                    "item_id": "mock_2",
                    "title": "المقارنة بين القيمة النظرية والمقاسة",
                    "page_refs": [first_page],
                    "max": 4.0,
                    "awarded": 3.0,
                    "status": "partial",
                    "severity": "major",
                    "evidence": evidence,
                    "why_lost_ar": "(Mock) لا يوجد حساب لنسبة الخطأ المئوية.",
                    "ta_rule": "حساب نسبة الخطأ المئوية",
                    "fix_steps_ar": ["أضف جدولاً: القيمة النظرية، القيمة المقاسة، نسبة الخطأ %."],
                },
                {
                    "item_id": "mock_3",
                    "title": "جودة لقطات الشاشة",
                    "page_refs": [first_page],
                    "max": 3.0,
                    "awarded": 0.0,
                    "status": "missing",
                    "severity": "critical",
                    "evidence": evidence,
                    "why_lost_ar": "(Mock) لا توجد لقطات شاشة واضحة مع Cursor وقيم Peak-to-Peak.",
                    "ta_rule": "إظهار Cursor وقيم Peak-to-Peak",
                    "fix_steps_ar": ["التقط لقطة شاشة تُظهر Cursor وقيمة Peak-to-Peak."],
                },
            ],
            "strengths_ar": ["(Mock) الملف قُرئ بنجاح واستُخرج نص الصفحات."],
            "resubmission_checklist_ar": [
                "أضف GND لكل دائرة.",
                "أضف حساب نسبة الخطأ %.",
                "لقطات شاشة واضحة بخلفية بيضاء.",
            ],
            "limitations_ar": [
                "(Mock) لم يتم استدعاء أي موديل ذكاء اصطناعي — شغّل بمفتاح Gemini لتقييم حقيقي."
            ],
        }

        usage = {
            "model": "mock",
            "latency_ms": 0,
            "prompt_tokens": 0,
            "output_tokens": 0,
            "pages_with_text": len(pages),
            "images": len(image_paths),
        }
        return json.dumps(result, ensure_ascii=False), usage
