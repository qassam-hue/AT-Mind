# TA-Mind — المُعيد الإلكتروني الذكي ومُقيّم المعامل الشامل

> وثيقة داخلية لفريق TA-Mind (8 أعضاء).

## تشغيل MVP الكامل (الواجهة + المحرك) — الرحلة كاملة

المطلوب: **Python 3.11+** و **Node.js 20+**.

**1) شغّل خادم التقييم (Backend) — نافذة طرفية أولى:**
```powershell
cd backend
.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart google-genai pymupdf pydantic pydantic-settings python-dotenv
.venv\Scripts\python.exe -m uvicorn app.mvp_app:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger: http://127.0.0.1:8000/docs · `GET /health`

**2) شغّل الواجهة (Frontend) — نافذة طرفية ثانية:**
```powershell
cd frontend
npm install
npm run dev
```
- افتح: http://localhost:3000
- الواجهة تتصل افتراضياً بـ `http://localhost:8000` (يمكن تغييره عبر `NEXT_PUBLIC_API_BASE_URL`).

**3) الرحلة داخل الواجهة:**
1. **تقييم جديد** (`/new`) → الخطوة 1: اسم المساق والمعيد + شخصية المعيد (`persona.json`) أو فعّل **الشخصية التجريبية** (معمل LTspice — م. خالد) + قواعد مخصصة اختيارية.
2. الخطوة 2: ارفع **ملف المعيد** (PDF) — عينة جاهزة: `samples/golden-set/case_01/manual.pdf`.
3. الخطوة 3: ارفع **تقرير الطالب** (PDF) — عينة: `samples/golden-set/case_01/submission.pdf`، واختر **تلقائي (Gemini)** أو **تجريبي (Mock)**، ثم **ابدأ التقييم**.
4. صفحة النتيجة (`/evaluation/...`): الدرجة المتوقعة، الخلاصة، جدول البنود، الملاحظات التفصيلية + خطوات الإصلاح، قائمة إعادة التسليم، وزر الطباعة/PDF.
5. **لوحة التحكم** (`/dashboard`): سجل آخر 20 تقييماً (محفوظ في متصفحك — localStorage) مع العرض والحذف.

> **قيود نسخة MVP:** بدون قاعدة بيانات وبدون حسابات — التقييمات تُحفظ في متصفحك فقط؛ الملفات تُعالَج مؤقتاً على الخادم ثم تُحذف. الوضع التجريبي (Mock) يُرجع نتيجة ثابتة (5/10) لاختبار الواجهة بدون استهلاك حصة API.

## تشغيل MVP (سكربت التقييم) — أسرع طريق

المطلوب: **Python 3.11+** فقط (لا واجهة، لا قاعدة بيانات).

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python.exe -m pip install pymupdf pydantic pydantic-settings python-dotenv
# (اختياري) عينات تجريبية: manual.pdf + submission.pdf + persona.json
.venv\Scripts\python.exe scripts\make_samples.py
# تجربة بدون مفتاح API (نتيجة وهمية لاختبار الخطوات):
.venv\Scripts\python.exe scripts\grade.py --manual ..\samples\golden-set\case_01\manual.pdf --submission ..\samples\golden-set\case_01\submission.pdf --persona ..\samples\golden-set\case_01\persona.json --provider mock --out result.json
```

**للتقييم الحقيقي عبر Gemini:**
1. `pip install google-genai`
2. انسخ `.env.example` → `.env` وضع `GEMINI_API_KEY=...` (مجاني من [aistudio.google.com](https://aistudio.google.com))
3. شغّل نفس الأمر **بدون** `--provider mock`.

## تشغيل API (اختياري — نفس المحرك عبر HTTP)

```powershell
cd backend
.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart
.venv\Scripts\python.exe -m uvicorn app.mvp_app:app --host 127.0.0.1 --port 8000 --reload
```

- Swagger: http://127.0.0.1:8000/docs
- `GET /health`
- `POST /grade` — multipart: `manual` (PDF) + `submission` (PDF) + `persona` (JSON) + اختياري: `custom_rules` و `provider=mock|gemini`

```bash
curl -X POST http://127.0.0.1:8000/grade \
  -F "manual=@samples/golden-set/case_01/manual.pdf" \
  -F "submission=@samples/golden-set/case_01/submission.pdf" \
  -F "persona=@samples/golden-set/case_01/persona.json" \
  -F "provider=mock"
```

## الاختبارات

```powershell
cd backend
.venv\Scripts\python.exe -m pytest -q
```

## الملفات (الدليل)

- **PDF الرئيسي:** `TA-Mind_دليل_المشروع_الكامل.pdf` (على سطح المكتب) — شرح من الألف إلى الياء.
- **خطة 4 أسابيع (تفصيلية):** `docs/weeks/`
  - `WEEK_0_72HOURS.md` — أول 72 ساعة (قرارات + عقود + عينات)
  - `WEEK_1_FOUNDATION.md` — تأسيس + CLI + Ingestion + DB + Design
  - `WEEK_2_CORE.md` — Two-Pass + Persona + Worker + Auth + Results UI
  - `WEEK_3_INTEGRATION.md` — Resubmission + Security + UAT + 5 معامل
  - `WEEK_4_RELEASE.md` — Release + Performance + Pitch + Demo

## هيكل المستودع (مقترح)
```
ta-mind/
  backend/     (FastAPI + PyMuPDF + agents)
  frontend/    (Next.js + Tailwind)
  docs/        (openapi.yaml, schemas, weeks, threat-model, runbooks)
  samples/     (golden-set, lab-manuals, submissions, personas)
  .github/workflows/
```

## روابط سريعة
- المعمارية: PDF §7
- محرك التقييم: PDF §11
- الأمان: PDF §13
- الفريق والأدوار: PDF §14
- خطة 4 أسابيع: PDF §15
- المخاطر: PDF §17

## القاعدة الذهبية
**لا واجهة قبل أن يعمل محرك التقييم، ولا دمج قبل تثبيت العقد.**
