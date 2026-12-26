"""CLI grader: python grade.py --manual lab.pdf --submission report.pdf --persona khaled.json

Examples:
  # تجربة بدون مفتاح API (نتيجة وهمية لاختبار الخطوات فقط)
  python scripts/grade.py --manual manual.pdf --submission report.pdf --persona persona.json --provider mock

  # تقييم حقيقي عبر Gemini
  python scripts/grade.py --manual manual.pdf --submission report.pdf --persona persona.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.services.pipeline import grade_files


async def main():
    ap = argparse.ArgumentParser(description="TA-Mind CLI grader")
    ap.add_argument("--manual", required=True, help="ملف المعيد (Lab Manual) PDF")
    ap.add_argument("--submission", required=True, help="تقرير الطالب PDF")
    ap.add_argument("--persona", required=True, help="ملف شخصية المعيد JSON")
    ap.add_argument("--custom-rules", default="", help="قواعد إضافية من الطالب (اختياري)")
    ap.add_argument("--provider", default=settings.ai_provider, help="gemini | mock")
    ap.add_argument("--out", default=None, help="حفظ النتيجة في ملف JSON (اختياري)")
    args = ap.parse_args()

    persona = json.loads(Path(args.persona).read_text(encoding="utf-8"))
    try:
        output = await grade_files(
            manual_path=args.manual,
            submission_path=args.submission,
            persona=persona,
            custom_rules=args.custom_rules,
            provider_name=args.provider,
            attachments_dir=os.environ.get("TA_ATTACHMENTS_DIR"),
        )
    except (RuntimeError, ValueError) as e:
        raise SystemExit(str(e))

    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"Wrote {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    asyncio.run(main())
