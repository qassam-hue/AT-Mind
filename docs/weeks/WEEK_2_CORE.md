# WEEK 2 — النواة والـ API وبصمة المعيد (Core)

**الهدف:** تحويل السكربت إلى خدمة: رفع → طابور → تقييم → حفظ → عرض. + تثبيت Persona ككائن مخزّن.
**القاعدة:** Two-Pass Prompt + Guardrails + Persona Engine.

---

## Day 1 (الأحد) — Two-Pass + Validator

### 1.1 Two-Pass Implementation (نورهان + لمى)
- **Pass A (Evidence):** استخراج الأدلة لكل صفحة/سؤال: "ماذا نرى؟ هل العنصر موجود؟ ما الاقتباس؟"
- **Pass B (Grade):** طابق الأدلة مع Rubric، احسب الدرجة وأسباب الخصم.
- **Validate:** تحقق JSON، مجموع الدرجات، الدليل، منع الحل.

### 1.2 Pydantic Schemas (نورهان)
- `EvaluationResult` schema (من `evaluation.schema.json`).
- `TA Persona` schema.
- Validator: сумма awarded ≤ max، المجموع الكلي = сумма البنود.

### 1.3 Guardrails v1 (نورهان + لمى)
- مخطط بلا حقول حل.
- فلتر: رفض الكتل البرمجية الطويلة في `fix_steps`.
- `unverified` status عندما لا يوجد دليل.
- Prompt injection: عزل محتوى الملف داخل `<untrusted_document>`.

---

## Day 2 (الاثنين) — Persona Engine + Storage

### 2.1 Persona CRUD (جنان)
- `GET/POST /api/v1/tas/{id}/personas`
- إصدار (version) جديد при каждом تعديل.
- `is_active` flag.

### 2.2 Persona Builder UX (بتول)
- Figma: sliders للأوزان، red flags، required elements.
- معاينة أثر تغيير الأوزان.

### 2.3 Storage + Signed URLs (عبد العزيز + صالح)
- Supabase Storage integration.
- رفع multipart عبر API.
- signed URLs (قصيرة العمر).

### 2.4 Manual Snapshot (عبد العزيز)
- تحليل ملف المعيد مرة واحدة لكل hash.
- تخزين `manual_hash` + `requirements` + `rubric`.

---

## Day 3 (الأربعاء) — Integration Day 2

### 3.1 Worker (الليدر + عبد العزيز)
- RQ/Celery + Redis (أو BackgroundTasks initially).
- Task: `evaluate_submission(submission_id, persona_version, custom_rules)`.
- Retries + timeout + cancellation.

### 3.2 Orchestrator v0 (الليدر)
- ربط: Upload → Ingestion → Evidence Pack → Prompt → AI → Validate → Save.
- حالة: `queued → processing → completed | failed`.

### 3.3 Auth/RBAC (صالح)
- register/login/me.
- حماية كل endpoint.
- rate limiting + CORS.

### 3.4 Frontend: Results Dashboard (عبد الرحمن)
- Score ring + Rubric table + Issue cards.
- PDF viewer (react-pdf) + page jump.

---

## Day 4 (الخميس) — Demo + Eval Harness

### 4.1 Eval Harness v1 (نورهان)
- تشغيل 10 عينات.
- حساب MAE، Top-3 agreement، JSON validity، hallucination، leaks، latency، cost.
- تقرير (CSV + markdown).

### 4.2 Demo داخلي
- رحلة كاملة على staging: register → upload → result.

### 4.3 Retro
- تعديل واحد للأسبوع 3.

---

## Day 5-7 — تحسين + توثيق

- إصلاح أخطاء Integration.
- نورهان: Persona injection tests.
- جنان: Analytics endpoints v1.
- بتول: Hi-Fi Persona Builder + Result.
- عبد Rahman: Resubmission UI skeleton.
- لمى: مراجعة أولى للنتائج (MAE، hallucination).

---

## Gate 2 ( نهاية Week 2)
- [ ] رحلة كاملة على staging (register → upload → result)
- [ ] Two-Pass يعمل + JSON صالح consistently
- [ ] Persona CRUD + versioning
- [ ] Auth/RBAC + signed URLs + rate limit
- [ ] Worker + Orchestrator v0
- [ ] Results Dashboard + PDF viewer
- [ ] Eval Harness v1 يعطي أرقاماً
- [ ] Manual snapshot (caching)

**Gate 2 fail → لا تنتقل للأسبوع 3.**

---

## مخرجات Week 2
- `backend/app/workers/tasks.py`
- `backend/app/agents/guardrails.py`
- `backend/app/api/evaluations.py`, `tas.py`, `submissions.py`
- `frontend/app/evaluation/[id]/page.tsx`
- `frontend/components/pdf-viewer.tsx`
- `backend/tests/` (unit + integration)
- Eval Harness v1 report

## مخاطر Week 2
- **Two-Pass latency** → profile + cache manual.
- **JSON invalid** → strict schema + retry once + log raw.
- **Persona injection bugs** → tests with adversarial inputs.
- **Worker complexity** → start with BackgroundTasks if needed.
