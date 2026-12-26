# WEEK 1 — التأسيس والنواة (Foundation)

**الهدف:** إثبات أن "قلب" المشروع يعمل: سكربت يقرأ PDF المعيد والطالب ويعيد تقييماً JSON معقولاً.
**القاعدة:** لا واجهة كاملة، لا نشر. تركيز كامل على محرك التقييم.

**سعة:** 8 أعضاء × 10-15 ساعة = 80-120 ساعة.

---

## Day 1 (الأحد) — Kickoff + Ingestion v1

### 1.1 Kickoff (60 min)
- مراجعة Week 0 deliverables.
- تأكيد owners (جدول §14.2 من PDF).
- تعيين "owner of the week" (الليدر) لتتبع Gates.

### 1.2 Ingestion v1 (عبد العزيز)
- تحسين PyMuPDF: نص + صور (200 DPI) + كشف Scanned.
- إضافة `page_count`, `scanned`, `language` detection.
- اختبار على 5 عينات.
- **Acceptance:** كل عينة تنتج `pages[]` مع نص+صورة.

### 1.3 DB Schema v1 (جنان)
- migrations: users, courses, tas, ta_personas, submissions, submission_files, evaluations, evaluation_items, prompt_versions.
- seed data: 2 courses, 2 TAs, 1 persona.
- **Acceptance:** `alembic upgrade head` يعمل.

### 1.4 Prompt Spec v0 (لمى)
- `docs/PROMPT_SPEC.md`: System prompt skeleton + Two-Pass strategy + Guardrails.
- اختيار 2-3 موديلات مرشحة.

### 1.5 Design System v0 (بتول)
- Figma: ألوان، خطوط (IBM Plex Sans Arabic / Cairo)، spacing، RTL rules.
- Design tokens (JSON).

---

## Day 2 (الاثنين) — Prompt v0 + CLI

### 2.1 Prompt v0 + CLI grade.py (نورهان)
```python
# backend/scripts/grade.py
# Usage: python grade.py --manual lab.pdf --submission report.pdf --persona khaled.json
```
- قراءة manual.pdf + submission.pdf.
- بناء Prompt (System + Manual summary + Persona + Rules + Schema).
- استدعاء AI (real أو mock).
- طباعة JSON صالح.
- **Acceptance:** JSON يمرّ через Pydantic validator.

### 2.2 Provider Adapter (نورهان + الليدر)
- `backend/app/agents/providers/base.py` (interface).
- `gemini.py` / `openai.py` (أحدهما على الأقل).
- إعدادات: temperature=0.1, structured output.

### 2.3 Threat Model review (صالح)
- مراجعة مع الليدر + تحديث.

### 2.4 Frontend scaffold (عبد الرحمن)
- Next.js + Tailwind + routing.
- Wizard (3 خطوات) بمock API.
- Types من OpenAPI.

---

## Day 3 (الأربعاء) — Integration Day 1

### 3.1 دمج Ingestion + Prompt
- عبد العزيز + نورهان: Evidence Pack → Prompt.
- اختبار على 2 عينات.

### 3.2 CI v1 (الليدر)
- GitHub Actions: lint (ruff/eslint) + pytest + build frontend.
- Badge في README.

### 3.3 Auth skeleton (صالح)
- JWT أو Supabase Auth (قرار Week 0).
- register/login/me endpoints.

### 3.4 Analytics schema (جنان)
- `evaluation_items` جاهز للتحليل.

---

## Day 4 (الخميس) — Demo + Review

### 4.1 Demo داخلي (30 min)
- عرض CLI على 2 عينات.
- قرار: نكمل/نعدل/نقص.

### 4.2 Retro (15 min)
- ما نجح؟ ما أبطأ؟ تعديل واحد للأسبوع 2.

### 4.3 Benchmark plan exec (لمى)
- تشغيل 2 موديلات على 5 عينات.
- تسجيل MAE (إن توفرت human scores)، JSON validity، latency، cost.

---

## Day 5-7 (الجمعة-الأحد) — تحسين + توثيق

- إصلاح أخطاء CLI.
- توثيق: README + how to run + known limitations.
- جنان: Analytics queries v0.
- بتول: Hi-Fi للنتيجة (Figma).
- عبد Rahman: PDF viewer skeleton.

---

## Gate 1 ( نهاية Week 1)
- [ ] CLI `grade.py` ينتج JSON صالح على ≥2 عينات
- [ ] Ingestion PDF (نص + صور) يعمل على 5 عينات
- [ ] DB migrations + seed data
- [ ] Auth skeleton (register/login)
- [ ] Frontend scaffold + Wizard بمock
- [ ] CI يمرّ (lint + test + build)
- [ ] Design System v0 (Figma)
- [ ] Benchmark plan (2 موديلات على 5 عينات) + تقرير مختصر
- [ ] Prompt Spec v0 موثّق

**Gate 1 fail → لا تنتقل للأسبوع 2.** عالجوا.

---

## مخرجات Week 1
- `backend/scripts/grade.py`
- `backend/app/agents/` (prompt_builder, schemas, providers)
- `backend/app/services/ingestion.py`
- `backend/app/db/` (models + migrations)
- `frontend/` (scaffold + wizard)
- `docs/PROMPT_SPEC.md`
- `docs/decisions.md` (محدّث)
- Benchmark report (مختصر)

## مخاطر Week 1
- **API موديل غير مستقر** → استخدموا mock fallback.
- **PyMuPDF لا يقرأ PDF ممسوح** → OCR اختياري (Tesseract) لاحقاً.
- **Scope creep** → MoSCoW (§6).
- **انشغال أعضاء** → قلّصوا النطاق (3 معامل بدل 5).
