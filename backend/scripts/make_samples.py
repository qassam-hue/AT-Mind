"""Generate simple sample PDFs (manual + student report) for local testing.

Uses Chrome headless (clean Arabic text extraction). Falls back to PyMuPDF if Chrome is missing.
Usage: python scripts/make_samples.py
Output: samples/golden-set/case_01/{manual.pdf, submission.pdf, persona.json, human_score.txt}
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE_DIR = ROOT / "samples" / "golden-set" / "case_01"
PERSONA_SRC = ROOT / "samples" / "personas" / "khaled_ltspice.json"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Segoe UI", Tahoma, Arial, sans-serif; font-size: 12.5pt; line-height: 1.9; direction: rtl; color: #1a2433; }
h1 { font-size: 18pt; color: #0b1f3a; border-bottom: 2px solid #0e7c7b; padding-bottom: 4px; }
h2 { font-size: 14pt; color: #0e7c7b; margin-top: 16px; }
li { margin-bottom: 4pt; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
"""

MANUAL_PAGES = [
    """
    <h1>معمل الدوائر الكهربائية — التجربة الثالثة</h1>
    <h2>دائرة مقسم الجهد (Voltage Divider) — دليل المعيد</h2>
    <p><b>الهدف:</b> قياس جهد الخرج لدائرة مقسم الجهد ومقارنته بالقيمة النظرية باستخدام LTspice.</p>
    <p><b>الأدوات:</b> برنامج LTspice، مقاومتان (R1 = 1kΩ، R2 = 2kΩ)، مصدر جهد 10V.</p>
    <h2>خطوات العمل</h2>
    <ol>
      <li>ارسم الدائرة في LTspice مع رمز الأرضي GND.</li>
      <li>شغّل التحليل واقرأ جهد الخرج Vout.</li>
      <li>احسب القيمة النظرية: Vout = Vin × R2 / (R1 + R2).</li>
      <li>قارن القيمة النظرية بالمقاسة واحسب نسبة الخطأ المئوية.</li>
    </ol>
    <p><b>ملاحظة:</b> يجب أن تحتوي كل دائرة على رمز الأرضي GND، وأن تكون لقطة الشاشة بخلفية بيضاء.</p>
    """,
    """
    <h1>معايير التقييم (Rubric) — من 10 درجات</h1>
    <ol>
      <li><b>رسم الدائرة (3 درجات):</b> وجود الأرضي GND في كل دائرة، وتوصيل صحيح للمقاومات والمصدر.</li>
      <li><b>لقطة الشاشة (3 درجات):</b> خلفية بيضاء، وضوح المخطط، إظهار Cursor وقيم Peak-to-Peak.</li>
      <li><b>النتائج والمناقشة (4 درجات):</b> مقارنة القيمة النظرية بالمقاسة، حساب نسبة الخطأ المئوية، وتفسير هندسي قصير للفرق.</li>
    </ol>
    <p><b>ملاحظات المعيد:</b> لقطة شاشة بدون محاور أو وحدات = خصم. نتيجة بدون تفسير = خصم. نسخ فقرة نظرية بلا ربط بالسؤال = خصم.</p>
    """,
]

SUBMISSION_PAGES = [
    """
    <h1>تقرير الطالب — التجربة الثالثة</h1>
    <p><b>الاسم:</b> طالب تجريبي &nbsp; | &nbsp; <b>الرقم الجامعي:</b> 000000</p>
    <h2>الهدف</h2>
    <p>قياس جهد الخرج لدائرة مقسم الجهد باستخدام LTspice ومقارنته بالقيمة النظرية.</p>
    <h2>رسم الدائرة</h2>
    <p>تم رسم الدائرة في LTspice باستخدام المقاومتين R1 = 1kΩ و R2 = 2kΩ ومصدر جهد 10V.</p>
    <p>(لقطة الشاشة: المخطط مرسوم لكن رمز الأرضي GND غير موجود، وخلفية الشاشة داكنة.)</p>
    """,
    """
    <h1>النتائج والمناقشة</h1>
    <p><b>القيمة النظرية:</b> Vout = 10 × 2 / (1 + 2) = 6.67V</p>
    <p><b>القيمة المقاسة:</b> Vout = 6.60V</p>
    <p><b>المناقشة:</b> القيمة المقاسة قريبة من القيمة النظرية.</p>
    <p>لم يتم حساب نسبة الخطأ المئوية.</p>
    <h2>الخلاصة</h2>
    <p>نتيجة التجربة متوافقة مع النظرية.</p>
    """,
]


def _find_browser() -> str | None:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    return None


def _write_pdf(path: Path, pages_html: list[str], title: str) -> None:
    body = "\n".join(f'<div class="page">{html}</div>' for html in pages_html)
    html = (
        '<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
        f"<title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>"
    )
    browser = _find_browser()
    if browser:
        with tempfile.TemporaryDirectory(prefix="ta_samples_") as tmp:
            html_path = Path(tmp) / "page.html"
            html_path.write_text(html, encoding="utf-8")
            subprocess.run(
                [
                    browser,
                    "--headless=new",
                    "--disable-gpu",
                    "--no-sandbox",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={path}",
                    html_path.as_uri(),
                ],
                check=True,
                capture_output=True,
                timeout=90,
            )
        return

    # Fallback: PyMuPDF (Arabic text extraction may be imperfect)
    import pymupdf

    doc = pymupdf.open()
    for page_html in pages_html:
        page = doc.new_page(width=595, height=842)
        page.insert_htmlbox(
            pymupdf.Rect(45, 45, 550, 797),
            f"<html><body>{page_html}</body></html>",
            css=CSS,
        )
    doc.set_metadata({"title": title})
    doc.save(str(path))
    doc.close()


def main() -> None:
    CASE_DIR.mkdir(parents=True, exist_ok=True)

    _write_pdf(CASE_DIR / "manual.pdf", MANUAL_PAGES, "Lab Manual - Voltage Divider")
    _write_pdf(CASE_DIR / "submission.pdf", SUBMISSION_PAGES, "Student Report - Voltage Divider")

    shutil.copyfile(PERSONA_SRC, CASE_DIR / "persona.json")
    (CASE_DIR / "human_score.txt").write_text("5.5\n", encoding="utf-8")

    print("Created samples in:", CASE_DIR)
    for f in sorted(CASE_DIR.iterdir()):
        print(f"  {f.name}  ({f.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
