# TA-Mind — دليل المطور الشامل (من الصفر)

> **الهدف:** فهم كل شيء من الصفر — ماذا نبني، كيف يعمل، كيف نحلل، كيف نطور، كيف نختبر، كيف ننشر.
> **القراء:** جميع أعضاء الفريق (8 أشخاص).
> **التحديث:** 25 تشرين الثاني 2026.

---

## 1. ماذا نبني؟ (What are we building?)

### 1.1 الفكرة بجملة
**TA-Mind** = "مُعيد إلكتروني شخصي" لطلاب الكليات الهندسية.
- الطالب يرفع: **ملف المعيد** (Lab Manual) + **تقريره** (PDF) + **وصف أسلوب المعيد**.
- النظام يرجع: **درجة متوقعة** + **أين خسر الدرجات ولماذا** + **كيف يصلحها** — **بدون حل جاهز**.

### 1.2 لماذا؟ (المشكلة)
1. **خسارة درجات غير متوقعة:** طالب يسهر ساعات، ثم يخسر درجات لتفاصيل لم ينتبه لها (محور غير موضح، لقطة شاشة داكنة، لا مقارنة نظرية/عملية).
2. **اختلاف معايير التقييم:** كل معيد له "بصمة" (أحدهم يركّز على الكود، آخر على لقطات الشاشة، ثالث على النظري).
3. **لا تغذية راجعة قبل التسليم:** LMS تعطيك الدرجة بعد التسليم. AI عام لا يعرف الـ Rubric.

### 1.3 ما ليس هو (خارج النطاق MVP)
- ❌ توليد حلول/أكواد جاهزة (ممنوع منتجياً)
- ❌ قراءة DWG (صيغة مغلقة — نطلب DXF/PDF)
- ❌ تكامل LMS (Moodle)
- ❌ تطبيق موبايل
- ❌ تدريب موديل خاص

---

## 2. كيف يعمل النظام؟ (End-to-End Flow)

```
┌─────────────────────────────────────────────────────────────────┐
│  1. الطالب (Frontend)                                           │
│     يختار: مساق + معيد + قواعد مخصصة                           │
│     يرفع: Lab Manual (PDF) + تقرير (PDF) + ملفات مصدرية        │
└────────────────────────┬────────────────────────────────────────┘
                         │ HTTP POST (multipart)
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. Backend (FastAPI)                                           │
│     • التحقق من الملفات (نوع، حجم، magic bytes)                │
│     • حفظ في Storage (Supabase)                                 │
│     • إنشاء Submission (status: queued)                         │
│     • إنشاء Evaluation (status: processing)                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. Ingestion (PyMuPDF)                                         │
│     • استخراج نص كل صفحة                                        │
│     • تحويل كل صفحة → صورة PNG (200 DPI)                        │
│     • كشف Scanned (إذا نص < 50 حرف/صفحة)                       │
│     • تحليل ملفات مصدرية (.circ, .asc, .dxf, .py, .cpp)        │
│     • تجهيز Evidence Pack                                       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. Manual Snapshot (caching)                                   │
│     • تحليل ملف المعيد مرة واحدة لكل hash                       │
│     • استخراج: متطلبات (checklist) + ملخص + Rubric              │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. Prompt Builder                                              │
│     System Prompt + Lab Manual + TA Persona + Custom Rules       │
│     + Student Pages (text + images) + Attachments + Schema       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  6. AI Provider (Gemini/OpenAI/Claude)                          │
│     • إرسال Prompt + صور                                         │
│     • structured output (JSON)                                   │
│     • temperature: 0.1 ( determinism)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  7. Validator + Guardrails                                      │
│     • Parse JSON (Pydantic)                                      │
│     • Clamp scores (awarded ≤ max, sum = predicted)              │
│     • Check solution leaks (no code blocks in fix_steps)          │
│     • Validate evidence (page_refs + evidence for non-complete)   │
│     • Sanitize (trim long text)                                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  8. Persist + Respond                                           │
│     • حفظ Evaluation + EvaluationItems في DB                    │
│     • status: completed                                          │
│     • إرجاع JSON للواجهة                                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│  9. Frontend (Results Dashboard)                                │
│     • Score Ring (درجة / max)                                   │
│     • Rubric Table (معيار | درجة | حالة)                        │
│     • Issue Cards (صفحة + دليل + سبب خصم + خطوات إصلاح)        │
│     • PDF Viewer (انتقال للصفحة)                                │
│     • Resubmission Checklist                                    │
│     • "أعدت التعديل — افحص من جديد"                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. تفكيك كل طبقة (Layer by Layer)

### 3.1 Frontend (Next.js + Tailwind)

**الملفات:**
```
frontend/
  app/
    page.tsx              # Landing page
    layout.tsx            # Root layout (RTL, Navbar)
    globals.css           # Tailwind base
    new/page.tsx          # Wizard (3 خطوات: سياق → manual → submission)
    dashboard/page.tsx    # قائمة التسليمات
    evaluation/[id]/page.tsx  # نتيجة التقييم
    privacy/page.tsx      # سياسة الخصوصية
  components/
    navbar.tsx            # شريط التنقل
    score-ring.tsx        # حلقة الدرجة (SVG)
    issue-card.tsx        # بطاقة ملاحظة
    pdf-viewer.tsx        # عارض PDF (react-pdf)
  lib/
    api.ts                # API client
  package.json
  tsconfig.json
  tailwind.config.ts
```

**المسؤول:** عبد الرحمن (UI) + بتول (UX/Design).

**حالات كل شاشة ( bắt buộc):** Loading, Empty, Error, Partial.

### 3.2 Backend (FastAPI)

**الملفات:**
```
backend/
  app/
    main.py               # FastAPI app + CORS + routers
    core/
      config.py           # Settings (pydantic-settings, .env)
      security.py         # JWT, bcrypt, hash/verify
    db/
      session.py          # SQLAlchemy engine + SessionLocal + Base
      models.py           # 10 ORM models
    api/
      health.py           # GET /health
      auth.py             # register, login, me
      courses.py          # CRUD courses
      tas.py              # CRUD TAs + personas (versioned)
      submissions.py      # upload multipart
      evaluations.py      # create, get, list, resubmit
      analytics.py        # overview metrics
    services/
      ingestion.py        # PDF → text + images (PyMuPDF)
      parsers.py          # .circ, .asc, .dxf, code
      grading.py          # orchestration (ingestion → prompt → AI → guardrails → persist)
    agents/
      schemas.py          # Pydantic: EvaluationResult, TAPersona, BreakdownItem
      prompt_builder.py   # build_prompt() → (text, image_paths)
      guardrails.py       # sanitize, check_solution_leak, validate_evidence
      providers/
        base.py           # AIProvider interface
        gemini.py         # Gemini adapter
    workers/
      tasks.py            # background task (placeholder)
      runner.py           # RQ worker entrypoint
    scripts/
      grade.py            # CLI grader
      eval_harness.py     # benchmark runner
  tests/
    test_schemas.py
    test_parsers.py
  alembic/              # DB migrations
  pyproject.toml
```

**المسؤول:** جنان (DB/APIs) + صالح (Auth/Security) + عبد العزيز (Ingestion/Parsers/Worker).

### 3.3 Database (PostgreSQL)

**الجداول (10):**
| الجدول | الغرض |
|--------|-------|
| `users` | حسابات (student/admin) |
| `courses` | المساق/المعمل |
| `tas` | المعيد مرتبط بالمساق |
| `ta_personas` | بصمة المعيد (JSON versioned) |
| `submissions` | تسليم (status, parent for resubmit) |
| `submission_files` | ملفات التسليم (report/manual/source) |
| `evaluations` | رأس التقييم (score, model, prompt_version, latency, cost) |
| `evaluation_items` | بند لكل معيار (page_refs, awarded, evidence, why_lost, fix_steps) |
| `prompt_versions` | إصدارات Prompt (للتتبع) |
| `audit_logs` | سجل أمني/تحليلي |

### 3.4 AI Engine

**المكونات:**
1. **Context Builder** — يجمع ملف المعيد (ملخص + متطلبات)، persona، قواعد مخصصة، صور الصفحات.
2. **Prompt Builder** — قوالب إصدارات (v0/v1/v2) مع تعليمات النظام + قواعد المنع + المخطط.
3. **Provider Adapter** — واجهة موحدة (Gemini/OpenAI/Claude) + fallback.
4. **Validator & Guardrails** — تحقق JSON، تصحيح، منع تسريب الحل، فحص الادعاءات.

**المسؤول:** لمى (معمارية) + نورهان (تنفيذ).

---

## 4. محرك التقييم خطوة بخطوة (Grading Pipeline)

### Step 1: Ingestion (تفكيك الملفات)
```python
# backend/app/services/ingestion.py
pack = ingest_pdf(pdf_path, out_dir, dpi=200)
# Returns: EvidencePack with pages (text + image_path + dimensions) + metadata
```
- **PyMuPDF** يستخرج النص + يحوّل كل صفحة لصورة PNG (200 DPI).
- **كشف Scanned:** إذا نص < 50 حرف/صفحة → scanned.
- **الملفات الهندسية:** `.circ` (XML), `.asc` (text), `.dxf` (text), code files → تمثيل نصي منظم.

### Step 2: Manual Snapshot (تخزين مؤقت)
- تحليل ملف المعيد **مرة واحدة** لكل hash.
- استخراج: متطلبات (checklist) + ملخص + Rubric.
- تخزين في DB (manual_hash + requirements + rubric).

### Step 3: Prompt Building
```python
# backend/app/agents/prompt_builder.py
prompt, image_paths = build_prompt(
    manual_summary="...",
    manual_requirements=["req1", "req2"],
    persona={...},           # TA Persona JSON
    custom_rules="...",       # student's custom rules
    evidence_pack={...},     # pages + attachments + metadata
    output_schema={...},     # JSON schema
)
```
**الـ Prompt يتضمن 8 أقسام:**
1. `[SYSTEM]` — تعليمات النظام + قواعد صارمة (لا حل، دليل لكل ملاحظة، JSON فقط)
2. `[LAB MANUAL - SUMMARY]` — ملخص ملف المعيد
3. `[LAB MANUAL - REQUIREMENTS]` — قائمة متطلبات قابلة للفحص
4. `[TA PERSONA]` — بصمة المعيد (JSON)
5. `[CUSTOM RULES]` — قواعد الطالب المخصصة
6. `[STUDENT PAGES]` — نص + صورة كل صفحة
7. `[ATTACHMENTS]` — ملخص الملفات الهندسية
8. `[OUTPUT SCHEMA]` — JSON Schema
9. `[REMINDER]` — "لا حلول. لا اختراع. JSON فقط."

### Step 4: AI Call
```python
# backend/app/agents/providers/gemini.py
provider = GeminiProvider()
raw, usage = await provider.generate(prompt, image_paths)
# temperature: 0.1 (determinism)
# structured output: JSON
```

### Step 5: Parse + Validate
```python
# backend/app/agents/schemas.py
data = json.loads(raw)  # or extract from markdown
result = EvaluationResult(**data)  # Pydantic validation
```
**Pydantic يتحقق:**
- `awarded ≤ max` (كل بند)
- `sum(awarded) = predicted_score` (تصحيح تلقائي)
- `predicted_score ≤ max_score`
- `status` ∈ {complete, partial, missing, unverified}
- `severity` ∈ {minor, major, critical}
- `confidence` ∈ {low, medium, high}

### Step 6: Guardrails
```python
# backend/app/agents/guardrails.py
result, problems = run_guardrails(result)
```
**3 فحوصات:**
1. **Sanitize:** clamp scores (0 ≤ awarded ≤ max)، trim long text.
2. **Solution Leak Check:** رفض الكتل البرمجية الطويلة في `fix_steps` (regex).
3. **Evidence Validation:** كل بند (partial/missing) يجب أن يكون له `evidence` + `page_refs` (أو status=unverified).

### Step 7: Persist
```python
# Save Evaluation + EvaluationItems in DB
# status: completed
# Return JSON to frontend
```

---

## 5. كيف نبدأ العمل (Setup)

### 5.1 المتطلبات (Prerequisites)
- **Python 3.11+** (actual, not Microsoft Store stub)
- **Node.js 20+**
- **Git**
- **Docker** (اختياري، للـ DB/Redis)

### 5.2 Clone & Setup
```bash
git clone https://github.com/your-org/ta-mind.git
cd ta-mind

# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/Mac
pip install -e ".[dev]"
cp ../.env.example ../.env      # عبّئ المفاتيح

# Frontend
cd ../frontend
npm install

# Database (اختياري — Supabase cloud أو local Postgres)
# docker-compose up -d db redis
```

### 5.3 تشغيل
```bash
# Terminal 1: Backend
cd backend
.venv\Scripts\uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev

# Terminal 3: Worker (اختياري)
cd backend
.venv\Scripts\python -m app.workers.runner
```

### 5.4 URLs
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs (Swagger): http://localhost:8000/docs
- Health: http://localhost:8000/health

---

## 6. كيف نطور (Development Workflow)

### 6.1 قواعد Git
```
main (protected) ← develop ← feat/your-feature
```
- فروع: `feat/...`, `fix/...`, `chore/...`
- PR < 400 سطر، مراجع 1 على الأقل.
- Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`.
- لا تُرفع `.env` أو مفاتيح أو بيانات طلاب.

### 6.2 إيقاع العمل
| اليوم | الحدث |
|-------|-------|
| الأحد | Kickoff (60 min) — أهداف الأسبوع |
| يومياً | Standup (15 min) |
| الأربعاء | Integration Day — دمج على staging، لا ميزات جديدة |
| الخميس | Demo (30 min) + Retro (15 min) |
| الجمعة/السبت | Review جودة (لمى + نورهان + جنان) |

### 6.3 "Definition of Done"
- [ ] الكود يعمل محلياً + staging
- [ ] اختبارات وحدة/تكامل للجزء الحرج
- [ ] حالات loading/empty/error معالجة (للواجهة)
- [ ] توثيق قصير (كيف تشغّله؟ ما حدوده؟ من يملكه؟)
- [ ] مراجعة PR تمّت
- [ ] لا أسرار/بيانات حساسة

---

## 7. كيف نختبر (Testing)

### 7.1 تشغيل الاختبارات
```bash
cd backend
.venv\Scripts\pytest -q          # unit + integration
.venv\Scripts\ruff check .       # lint
```

### 7.2 Frontend
```bash
cd frontend
npm run lint
npm run build
```

### 7.3 CLI Grader (اختبار يدوي)
```bash
cd backend
.venv\Scripts\python scripts/grade.py \
  --manual ../samples/golden-set/case_01/manual.pdf \
  --submission ../samples/golden-set/case_01/submission.pdf \
  --persona ../samples/personas/khaled_ltspice.json \
  --out result.json
```

### 7.4 Eval Harness (قياس جودة AI)
```bash
cd backend
.venv\Scripts\python scripts/eval_harness.py --cases ../samples/golden-set
```
**المقاييس:**
- MAE (predicted vs human score) — هدف ≤ 1.0
- Top-3 issue agreement — هدف ≥ 70%
- Hallucination rate — هدف < 5%
- Solution leak rate — هدف 0
- Latency P95 — هدف < 90s
- Cost per eval — هدف < $0.30

---

## 8. كيف ننشر (Deployment)

### 8.1 البيئات
| البيئة | الغرض | كيف |
|--------|-------|-----|
| Local | تطوير يومي | Docker Compose أو Supabase cloud |
| Staging | دمج واختبار | نشر تلقائي من `develop`/`main` |
| Demo/Prod | العرض النهائي | نشر من وسم `v1.0.0` |

### 8.2 خطوات النشر (Staging)
1. Set env vars على المنصة.
2. Run migrations: `alembic upgrade head`.
3. Deploy backend (Docker أو platform).
4. Deploy frontend (Vercel).
5. Smoke test: `/health`, register, upload small PDF, evaluate.

### 8.3 Rollback
- Revert to previous tag: `git checkout v1.0.0-rc1`.
- Redeploy. DB migrations forward-only (test rollback on staging first).

---

## 9. من يفعل ماذا (Team Tasks by Week)

### Week 0 (72 ساعة) — تأسيس
| Day | المهمة | المالك |
|-----|--------|--------|
| 1 | اجتماع قرارات + repo + board + branch rules | الليدر |
| 1 | Threat Model v0 + Auth flow | صالح |
| 2 | evaluation.schema.json + persona.schema.json | لمى + نورهان |
| 2 | openapi.yaml v0 | الليدر + جنان + صالح |
| 2 | Supabase project + buckets | جنان + صالح |
| 2 | Scaffold Next.js + FastAPI | عبد Rahman + عبد العزيز |
| 3 | جمع 5 عينات (anonymized) | نورهان + جنان + الجميع |
| 3 | Wireframes 4 شاشات | بتول |
| 3 | Ingestion PDF (نص + صور) | عبد العزيز |
| 3 | DB Schema v0 + migrations | جنان |
| 3 | CLI grade.py skeleton | نورهان |
| 3 | Mock server من OpenAPI | عبد Rahman |
| 3 | Benchmark plan | لمى |

### Week 1 — نواة
- **عبد العزيز:** Ingestion v1 (نص + صور + كشف Scanned) + Storage
- **جنان:** DB Schema v1 + migrations + seed data + Analytics schema
- **لمى:** Prompt Spec v0 + benchmark (2-3 موديلات)
- **نورهان:** Prompt v0 + CLI grade.py + Provider Adapter + Eval Harness skeleton
- **صالح:** Threat Model review + Auth skeleton (JWT/Supabase)
- **عبد Rahman:** Frontend scaffold + Wizard (mock) + Types من OpenAPI
- **بتول:** Design System v0 (Figma) + RTL rules
- **الليدر:** CI v1 (lint + test + build) + Integration Day

### Week 2 — core
- **نورهان:** Two-Pass + Pydantic validator + Guardrails v1 + Persona injection tests
- **لمى:** Two-Pass Spec + Persona Schema + Guardrails Spec + مراجعة أولى
- **جنان:** Persona CRUD + versioning + Analytics endpoints v1
- **بتول:** Persona Builder UX (Figma) + Hi-Fi Result
- **عبد العزيز:** Storage + Signed URLs + Manual Snapshot (caching) + Worker
- **صالح:** Auth/RBAC + rate limiting + CORS
- **عبد Rahman:** Results Dashboard + PDF viewer + page jump
- **الليدر:** Orchestrator v0 + Worker + Staging + E2E skeleton

### Week 3 — integration
- **عبد العزيز:** Resubmission backend + caching + tuning
- **عبد Rahman:** Compare UI + Charts + Export PDF
- **جنان:** Analytics API v1 + CSV export
- **صالح:** Security (OWASP) + Privacy + Prompt injection tests
- **نورهان:** Prompt v2 + post-check + Eval Harness v1 (MAE, Top-3, hallucination, leaks)
- **لمى:** Error analysis + Rubric v2 + cost/latency optimization
- **بتول:** UAT (3-5 طلاب) + Accessibility (WCAG AA)
- **الليدر:** E2E (Playwright) + Monitoring (Sentry) + Demo data

### Week 4 — release
- **الليدر:** Release candidate + Pitch deck + Demo script + Backup plan
- **لمى:** Eval Report final + Model Card + limitations
- **نورهان:** Regression suite + solution leak check + demo data
- **عبد العزيز:** Performance + bug fixes + deploy
- **جنان:** Final analytics + DB docs
- **صالح:** Security final review + incident checklist
- **عبد Rahman:** Polish + Demo mode
- **بتول:** Visual polish + slides + accessibility

---

## 10. مشاكل شائعة وحلولها (Troubleshooting)

### Backend
| المشكلة | السبب | الحل |
|---------|-------|------|
| `ModuleNotFoundError: app` | لم يتم تثبيت package | `pip install -e .` من مجلد backend |
| `DATABASE_URL` error | DB غير متاح | شغّل `docker-compose up -d db` أو استخدم Supabase |
| `GEMINI_API_KEY` empty | .env غير معبّأ | انسخ `.env.example` → `.env` وعبّئ المفاتيح |
| PyMuPDF import error | غير مثبت | `pip install pymupdf` |
| JSON invalid from AI | الموديل أرجع markdown | استخدم structured output / JSON schema mode |

### Frontend
| المشكلة | السبب | الحل |
|---------|-------|------|
| `Module not found: @/components/...` | tsconfig paths | تحقق من `tsconfig.json` paths |
| PDF viewer لا يعمل | workerSrc غير صحيح | تحقق من `pdfjs.GlobalWorkerOptions.workerSrc` |
| RTL خلل | direction غير محدد | تحقق من `<html dir="rtl" lang="ar">` |

### AI
| المشكلة | السبب | الحل |
|---------|-------|------|
| درجة 10/10 بلا أدلة | Guardrails ضعيفة | فعّل evidence validation + unverified status |
| الهلوسة (ملاحظات غير موجودة) | Prompt غير دقيق | Two-Pass (evidence → grade) + page_refs إلزامية |
| تسريب حل جاهز | Prompt غير صارم | Guardrails: solution leak detection + اختبارات |
| تكلفة مرتفعة | صور كبيرة + لا caching | ضغط الصور + cache manual + page selection |

---

## 11. المراجع (References)

| الملف | الوصف |
|-------|-------|
| `TA-Mind_دليل_المشروع_الكامل.pdf` | شرح من الألف إلى الياء (36 صفحة) |
| `TEAM_KICKOFF_BRIEF.md` | briefing للاجتماع (10 أقسام) |
| `docs/weeks/WEEK_0_72HOURS.md` | أول 72 ساعة (تفصيلي) |
| `docs/weeks/WEEK_1-4.md` | خطة 4 أسابيع (تفصيلي) |
| `docs/evaluation.schema.json` | عقد مخرج التقييم |
| `docs/persona.schema.json` | عقد بصمة المعيد |
| `docs/openapi.yaml` | عقد API |
| `docs/PROMPT_SPEC.md` | مواصفات Prompt |
| `docs/RUNBOOK.md` | deploy/rollback/incident |
| `docs/MODEL_CARD.md` | معلومات الموديل + حدود |
| `docs/decisions.md` | سجل القرارات |
| `README.md` | نظرة عامة + setup |

---

## 12. الخلاصة (TL;DR)

1. **المشروع:** AI grader لـ lab reports — درجة + أسباب خصم + خطوات إصلاح، بدون حل.
2. **المعمارية:** 4 طبقات (Ingestion → AI → Backend → Frontend).
3. **القلب:** `grade.py` → `ingestion` → `prompt_builder` → `AI` → `guardrails` → `DB`.
4. **القاعدة:** لا حل جاهز، دليل لكل ملاحظة، JSON ثابت.
5. **الخطة:** 4 أسابيع MVP (Week 0: contracts + samples).
6. **القاعدة الذهبية:** لا واجهة قبل أن يعمل محرك التقييم، ولا دمج قبل تثبيت العقد.

---

*تم إعداد هذا الدليل لفريق TA-Mind (8 أعضاء).*
*آخر تحديث: 25 تشرين الثاني 2026.*
