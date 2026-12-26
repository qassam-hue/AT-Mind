# TA-Mind — Team Kickoff Brief
**للاجتماع الأول · 30-45 دقيقة**

---

## 1. ماذا نبني؟ (30 ثانية)
**TA-Mind** = "مُعيد إلكتروني شخصي" لطلاب الهندسة.
- الطالب يرفع: ملف المعيد (Lab Manual) + تقريره (PDF) + وصف أسلوب المعيد.
- النظام يرجع: **درجة متوقعة** + **أين خسر الدرجات ولماذا** + **كيف يصلحها** — **بدون حل جاهز**.

**القاعدة الذهبية:** مُقيّم صارم لا حلّال.

---

## 2. ماذا أنجزنا هلق؟ (جاهز)
- ✅ **PDF شرح كامل** (36 صفحة) — على سطح المكتب.
- ✅ **Scaffold** (69 ملف): Backend (FastAPI) + Frontend (Next.js) + DB (10 جداول) + Ingestion + Parsers + Agents + Guardrails.
- ✅ **Contracts (v0)**: `evaluation.schema.json`, `persona.schema.json`, `openapi.yaml`.
- ✅ **خطة 4 أسابيع** تفصيلية (Week 0-4) في `docs/weeks/`.
- ✅ **CI workflow** + Runbook + Model Card + Privacy page.

---

## 3. التقنية (اختصار)
- **Backend:** Python + FastAPI + PyMuPDF + Supabase (Postgres + Storage)
- **Frontend:** Next.js + Tailwind + react-pdf
- **AI:** Multimodal (Gemini/OpenAI/Claude) — قابل للتبديل عبر Provider Adapter
- **القيمة الفارقة:** Two-Pass (evidence → grade) + TA Persona Engine + Guardrails (no solutions)

---

## 4. الأدوار (8 أعضاء)

| العضو | الدور | يملك | Week 0 task |
|-------|-------|------|-------------|
| **الليدر** | Orchestration & Automation | pipeline, CI/CD, deploy | repo + board + contracts freeze + deploy plan |
| **لمى** | AI Solutions Architect | model selection, prompt, eval | Prompt Spec v0 + benchmark plan + 10 samples list |
| **جنان** | Data & Backend | DB, APIs, analytics | Schema v0 + Supabase project + seed data |
| **صالح** | Cyber & Backend | auth, security, privacy | Threat Model v0 + Auth flow + upload rules |
| **عبد Rahman** | Frontend & Data | UI, PDF viewer, charts | Next.js scaffold + Wizard (mock) + mock server |
| **عبد العزيز** | Backend & Agent Integration | ingestion, parsers, worker | PDF ingestion + Storage + parsers test |
| **بتول** | UI/UX & Agent UX | design system, persona builder | Wireframes (4 screens) + design tokens |
| **نورهان** | Agent Engineering & Automation | prompt, structured output, eval | CLI grade.py + Prompt v0 + Schema v0 + 5 samples |

---

## 5. Week 0 (72 ساعة) — Checklist

### Day 1 (الأحد): قرارات + مستودع
- [ ] اجتماع قرارات (90 min): AI provider, Auth, hosting, labs count, retention, language
- [ ] إنشاء repo + Board + branch rules + PR template
- [ ] `docs/decisions.md` محدّث

### Day 2 (الاثنين): تجميد العقود
- [ ] `docs/evaluation.schema.json` (v0) — لمى + نورهان
- [ ] `docs/openapi.yaml` (v0) — الليدر + جنان + صالح
- [ ] `docs/persona.schema.json` — لمى
- [ ] Supabase project + buckets — جنان + صالح
- [ ] Scaffold (Next.js + FastAPI) — عبد Rahman + عبد العزيز

### Day 3 (الثلاثاء): عينات + تصميم + ingestion
- [ ] جمع 5 عينات حقيقية (anonymized) — نورهان + جنان + الجميع
- [ ] Wireframes 4 شاشات — بتول
- [ ] Ingestion PDF (نص + صور) يعمل على 2 عينات — عبد العزيز
- [ ] Threat Model v0 — صالح
- [ ] DB Schema v0 + migrations — جنان
- [ ] CLI `grade.py` يطبع JSON — نورهان
- [ ] Mock server من OpenAPI — عبد Rahman
- [ ] Benchmark plan — لمى

### Gate 0 (نهاية 72h)
- [ ] مستودع + Board + CI skeleton
- [ ] 3 schemas + OpenAPI v0 مجمّدة
- [ ] 5 عينات حقيقية
- [ ] Ingestion PDF يعمل
- [ ] CLI `grade.py` يطبع JSON (حتى لو mock)
- [ ] Wireframes 4 شاشات
- [ ] Threat Model v0

**إذا لم تُستوفَ Gate 0: لا تنتقل للأسبوع 1.**

---

## 6. قواعد العمل (مهم)
1. **No feature code before contracts freeze** (Day 2).
2. **No UI before CLI works** (Week 1).
3. **Integration every Wednesday** on staging — no new features that day.
4. **PR < 400 lines**, 1 reviewer (owner of area). Security/Upload PRs reviewed by صالح.
5. **No `.env`, keys, or student data** in Git.
6. **Daily standup 15 min**: ماذا أنجزت؟ ماذا بعد؟ ما العائق؟
7. **Sunday kickoff + Thursday demo + retro.**

---

## 7. كيف تشغّل محلياً (بعد تثبيت Python/Node)
```bash
# Backend
cd backend && python -m venv .venv && .venv\Scripts\activate
pip install -e ".[dev]" && cp ../.env.example ../.env
uvicorn app.main:app --reload   # http://localhost:8000

# Frontend
cd frontend && npm install && npm run dev   # http://localhost:3000
```

---

## 8. المخاطر (Top 3)
1. **العينات الحقيقية** — اجمعوا مبكراً (Day 3).
2. **Scope creep** — MoSCoW مكتوب (PDF §6). "لا" موثّقة (PDF §19).
3. **انشغال أعضاء** — 10-15 h/week. إذا أقل، مدّدوا إلى 6 أسابيع.

---

## 9. الملفات المرجعية
- **PDF الرئيسي:** `TA-Mind_دليل_المشروع_الكامل.pdf` (سطح المكتب) — 36 صفحة
- **Week plans:** `docs/weeks/WEEK_0_72HOURS.md` ... `WEEK_4_RELEASE.md`
- **Contracts:** `docs/evaluation.schema.json`, `docs/persona.schema.json`, `docs/openapi.yaml`
- **Runbook:** `docs/RUNBOOK.md`
- **Model Card:** `docs/MODEL_CARD.md`

---

## 10. السؤال (للاجتماع)
**"من سيتحدث إلى TAs/الطلاب لجمع 5 عينات (anonymized) بحلول Day 3؟"**
→ الجميع (الليدر ينسّق).
