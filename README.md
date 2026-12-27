# TA-Mind — المُعيد الإلكتروني الذكي ومُقيّم المعامل الشامل

تطبيق سطح مكتب لمُعيدي المختبرات وطلابهم: ترفع **دليل المعيد (PDF)** + **تقرير الطالب (PDF)** + **شخصية المعيد (JSON)** → تحصل على درجة متوقعة، تفصيل البنود، أسباب خسارة الدرجات، وخطوات إصلاح عملية — «مُقيّم صارم لا حلّال».

---

## ⬇️ للطلاب والمعيدين: تحميل `TA-Mind.exe` واستخدامه

1. حمّل **`TA-Mind.exe`** من صفحة الإصدارات: `https://github.com/qassam-hue/TA-Mind/releases/latest` (Windows 10/11 — 64 بت).
2. اضغط عليه مرتين. عند أول تشغيل قد يظهر تحذير SmartScreen لأن الملف غير موقّع رقمياً: اضغط **More info → Run anyway**.
3. ستفتح نافذة سوداء (لا تغلقها أثناء الاستخدام) ويفتح المتصفح تلقائياً على `http://127.0.0.1:8765/` (إن لم يفتح فانسخ العنوان يدوياً). إذا كان التطبيق مفتوحاً أصلاً ستُفتح نافذة المتصفح على النسخة الموجودة.
4. **تقييم جديد** → املأ اسم المساق والمعيد واختر الشخصية التجريبية (أو ارفع `persona.json`) → ارفع ملف المعيد → ارفع تقرير الطالب → اختر **«تقييم حقيقي — خدمة TA-Mind»** → **ابدأ التقييم** (10–90 ثانية، وأول طلب بعد خمول الخدمة قد يستغرق دقيقة).
5. النتيجة تُحفظ في متصفحك فقط (`localStorage` — آخر 20 تقييماً) وتظهر في **لوحة التحكم**؛ التحليل يجري على جهازك، ولا يُرسل إلى خدمة التقييم سوى النص المستخرج وصور صفحات تقرير الطالب اللازمة للتقييم.

**ماذا تحتاج أن تعرف؟**

- **بدون أي مفتاح API:** التطبيق يستخدم خدمة TA-Mind الجاهزة التي تحتفظ بمفتاح Gemini على خادم صاحب المشروع.
- **حدود يومية عادلة (تتجدد منتصف الليل بتوقيت UTC+3):** لكل جهاز **3** تقييمات حقيقية · لكل شبكة (IP) **5** · سقف الخدمة كلها **30** تقييماً في اليوم. تعرف المتبقي من صفحة **الإعدادات** داخل التطبيق.
- **المحاولة الفاشلة لا تُخصم من حصتك** (إذا تأخر المزوّد أو تعطّل).
- **الوضع التجريبي (Mock):** نتيجة ثابتة (5/10) لاختبار الخطوات — بدون إنترنت وبدون استهلاك الحصة.
- **المفاتيح الشخصية (اختياري):** من **الإعدادات** يمكنك حفظ مفتاح Gemini خاص بك (من [aistudio.google.com](https://aistudio.google.com)) — يُخزَّن على جهازك فقط في `%APPDATA%\TA-Mind\config.json` ويُستخدم بدلاً من الخدمة (بدون حدودها اليومية).
- **الخصوصية:** لا حسابات ولا قاعدة بيانات. سجل التقييمات في متصفح جهازك؛ الملفات تُعالَج مؤقتاً ثم تُحذف.
- **إيقاف التطبيق:** أغلق النافذة السوداء (أو `Ctrl+C`).

> الخدمة المجانية على Render تنام بعد ~15 دقيقة خمول؛ أول طلب بعدها يستغرق ~30–90 ثانية لتنشيطها. للتجربة الفورية استخدم Mock أو أعد المحاولة.

---

## 🛠️ لصاحب المشروع: الخدمة الوسيطة (Relay) على Render

```
TA-Mind.exe (جهاز المستخدم)  →  TA-Mind Relay (Render, FastAPI)  →  Gemini
   لا يحتوي أي مفتاح              GEMINI_API_KEY في متغيّر بيئة سرّي
```

- الكود: `relay/relay_server.py` · `relay/Dockerfile` · التفاصيل الكاملة: [`relay/README.md`](relay/README.md)
- النشر عبر Blueprint: ملف `render.yaml` في جذر المستودع.
  1. ادخل إلى [dashboard.render.com](https://dashboard.render.com) بحساب GitHub (`qassam-hue`).
  2. **New → Blueprint** → اختر مستودع `qassam-hue/TA-Mind` → Render يقرأ `render.yaml` ويجهّز خدمة `ta-mind-relay` (Docker · فرانكفورت · Free).
  3. عند الطلب ضع قيمة `GEMINI_API_KEY` (سرّية ولا تُحفظ في Git أبداً).
  4. بعد انتهاء البناء يصبح الرابط `https://ta-mind-relay.onrender.com` (تفحصه عبر `GET /health`).
  5. إن اختلف الرابط الفعلي (اسم محجوز) حدّث `relay_url` في `backend/app/core/config.py` ثم أعد بناء الـ exe وارفعه في Release جديد.

**متغيّرات بيئة الخدمة (تُعدَّل من لوحة Render بدون إعادة بناء الـ exe):**

| المتغيّر | الافتراضي | المعنى |
|---|---|---|
| `GEMINI_API_KEY` | — (سرّي) | مفتاح المالك على الخادم |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | الموديل |
| `DEVICE_DAILY_LIMIT` | `3` | حد التقييمات الحقيقية يومياً لكل جهاز (`-1` = بلا حد) |
| `IP_DAILY_LIMIT` | `5` | حد يومي لكل شبكة (IP) |
| `GLOBAL_DAILY_LIMIT` | `30` | سقف يومي عام للخدمة |
| `TZ_OFFSET_HOURS` | `3` | بداية اليوم (UTC+3) |
| `MAX_IMAGES` / `MAX_BODY_MB` | `12` / `45` | حد صفحات التقرير الواحد / حجم الطلب |

---

## 📦 بناء `TA-Mind.exe` بنفسك

المطلوب: **Python 3.11+** (بيئة `backend/.venv`) و **Node.js 20+**.

```powershell
# من جذر المستودع — يبني الواجهة (static export) ثم PyInstaller (ملف واحد ~44 ميغابايت) ويضع الناتج في dist\TA-Mind.exe
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1
# لإعادة البناء بدون إعادة بناء الواجهة:
powershell -ExecutionPolicy Bypass -File scripts\build_exe.ps1 -SkipFrontend
```

- ملف البناء: `backend/ta-mind.spec` (يضمّ `frontend/out` → `web` و `docs/evaluation.schema.json` → `docs`، ويجمع `google.genai` و `uvicorn` كوحدات مخفية).
- التطبيق المحلي: `backend/app/desktop.py` (يشغّل FastAPI على `127.0.0.1:8765` — يحاول المنافذ 8765..8784 — ويفتح المتصفح) · `desktop_app.py` (الـ API + الملفات الثابتة) · `desktop_entry.py` (نقطة دخول PyInstaller).
- **لا تُدرج أي مفتاح داخل الـ exe** — المفتاح إما في متغيّر بيئة على الخادم (Relay) أو يُدخله المستخدم في الإعدادات ويُحفظ في `%APPDATA%\TA-Mind\config.json`.
- متغيّرات بيئة مفيدة للتشغيل/الاختبار: `RELAY_URL` · `GEMINI_API_KEY` (وضع المطوّر) · `TA_MIND_PORT` · `TA_MIND_NO_BROWSER=1` · `TA_MIND_NO_PAUSE=1` · `TA_MIND_CONFIG_DIR`.
- إعدادات محلية: `GET /settings` (بدون المفتاح الكامل) · `PUT /settings` (حفظ/حذف مفتاح شخصي) · `GET /service-status?device_id=` (حالة الخدمة والحدود المتبقية).

---

## تشغيل MVP الكامل من المصدر (الواجهة + المحرك) — الرحلة كاملة

المطلوب: **Python 3.11+** و **Node.js 20+**.

**1) شغّل خادم التقييم (Backend) — نافذة طرفية أولى:**
```powershell
cd backend
.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart google-genai pymupdf pydantic pydantic-settings python-dotenv httpx
.venv\Scripts\python.exe -m uvicorn app.mvp_app:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger: http://127.0.0.1:8000/docs · `GET /health` · `GET /settings` · `GET /service-status`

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
3. الخطوة 3: ارفع **تقرير الطالب** (PDF) — عينة: `samples/golden-set/case_01/submission.pdf`، واختر محرّك التقييم (**تقييم حقيقي — خدمة TA-Mind**، أو **Gemini بمفتاحك الشخصي** إن حُفظ مفتاح، أو **تجريبي — Mock**)، ثم **ابدأ التقييم**.
4. صفحة النتيجة (`/evaluation?id=...`): الدرجة المتوقعة، الخلاصة، جدول البنود، الملاحظات التفصيلية + خطوات الإصلاح، قائمة إعادة التسليم، وزر الطباعة/PDF.
5. **لوحة التحكم** (`/dashboard`): سجل آخر 20 تقييماً (محفوظ في متصفحك — localStorage) مع العرض والحذف.
6. **الإعدادات** (`/settings`): حالة خدمة التقييم، الحدود اليومية المتبقية (الجهاز / الشبكة / العموم)، وخيار حفظ/حذف مفتاح Gemini شخصي.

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
.venv\Scripts\python.exe -m pip install fastapi uvicorn python-multipart httpx
.venv\Scripts\python.exe -m uvicorn app.mvp_app:app --host 127.0.0.1 --port 8000 --reload
```

- Swagger: http://127.0.0.1:8000/docs
- `GET /health`
- `GET /settings` · `PUT /settings` · `GET /service-status?device_id=`
- `POST /grade` — multipart: `manual` (PDF) + `submission` (PDF) + `persona` (JSON) + اختياري: `custom_rules` و `provider=gemini|relay|mock` (فارغ = تلقائي: مفتاح شخصي ← خدمة TA-Mind ← Mock) و `device_id`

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
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe -m pytest ../relay/tests -q   # اختبارات الخدمة الوسيطة (بدون شبكة)
cd ..\frontend
npm run lint
npx tsc --noEmit
npm run build                                           # ينتج frontend/out (static export)
```

## الملفات (الدليل)

- **PDF الرئيسي:** `TA-Mind_دليل_المشروع_الكامل.pdf` (على سطح المكتب) — شرح من الألف إلى الياء.
- **خطة 4 أسابيع (تفصيلية):** `docs/weeks/`
  - `WEEK_0_72HOURS.md` — أول 72 ساعة (قرارات + عقود + عينات)
  - `WEEK_1_FOUNDATION.md` — تأسيس + CLI + Ingestion + DB + Design
  - `WEEK_2_CORE.md` — Two-Pass + Persona + Worker + Auth + Results UI
  - `WEEK_3_INTEGRATION.md` — Resubmission + Security + UAT + 5 معامل
  - `WEEK_4_RELEASE.md` — Release + Performance + Pitch + Demo

## هيكل المستودع
```
TA-Mind/
  backend/              (FastAPI + PyMuPDF + agents + تطبيق سطح المكتب)
    app/desktop.py|desktop_app.py|desktop_entry.py   التطبيق المحلي + نقطة دخول الـ exe
    app/api/settings.py                              إعدادات المفتاح الشخصي + حالة الخدمة
    app/agents/providers/{gemini,relay,mock}.py      محرّكات التقييم
    ta-mind.spec                                     ملف بناء PyInstaller
  relay/                (الخدمة الوسيطة FastAPI + Dockerfile + اختبارات)
  render.yaml           (Render Blueprint لخدمة ta-mind-relay)
  scripts/build_exe.ps1 (بناء TA-Mind.exe)
  frontend/             (Next.js + Tailwind — static export إلى frontend/out)
  docs/                 (openapi.yaml, schemas, weeks, runbooks)
  samples/              (golden-set, lab-manuals, submissions, personas)
  .github/workflows/    (CI: backend + relay + frontend)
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

QUTB LABS — Precision AI Engineering | نبني العقل، ونتقن البناء
