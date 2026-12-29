# WEEK 0 — أول 72 ساعة (التأسيس)

**الهدف:** تثبيت "العقود" (Contracts) قبل any كود، وتجهيز مستودع وبيانات وتصميم أولي.
**القاعدة:** لا أحد يكتب feature code قبل تجميد العقود. من يخالف، PR يُرفض.

---

## Day 1 (الأحد) — قرارات + مستودع

### 1.1 اجتماع قرارات (90 دقيقة) — الليدر + لمى + صالح + جنان
**القرارات (سجّلوا في `docs/decisions.md`):**

| # | القرار | الخيارات | المالك |
|---|--------|----------|--------|
| 1 | مزود AI الأساسي | Gemini / OpenAI / Claude (benchmarked) | لمى |
| 2 | Auth | Supabase Auth vs FastAPI JWT | صالح |
| 3 | الاستضافة | Vercel+Render+Supabase vs VPS Docker | الليدر |
| 4 | النطاق (كم معمل؟) | 3 vs 5 معامل | الليدر + لمى |
| 5 | اللغة | عربي + مصطلحات إنجليزية (مُوصى) | بتول |
| 6 | سياسة الاحتفاظ | 30/90 يوم، حذف عند الطلب | صالح |
| 7 | حد حجم/صفحات | 25MB / 60 صفحة | عبد العزيز |
| 8 | من يجمع العينات؟ | الجميع (إخفاء هوية) | نورهان + جنان |

### 1.2 إنشاء المستودع
```bash
# الليدر
mkdir at-mind && cd at-mind
git init
# هيكل المجلدات (انظر docs/REPO_STRUCTURE.md)
mkdir -p backend/app/{api,core,db,services,parsers,agents,workers,tests} frontend docs samples .github/workflows
```

### 1.3 قواعد Git
- `main` محمي، لا دفع مباشر.
- فروع: `feat/...`, `fix/...`, `chore/...`
- PR < 400 سطر، مراجع 1 على الأقل (مالك المجال للأمان/الرفع يراجع صالح).
- Conventional Commits.
- لا تُرفع `.env` أو مفاتيح أو بيانات طلاب.

### 1.4 Board (GitHub Projects)
أعمدة: Backlog → Ready → In Progress → Review → Done. كل مهمة = Issue مع Owner + Week label.

**Deliverable Day 1:** مستودع + Board + قواعد فروع + قالب PR + `docs/decisions.md`.

---

## Day 2 (الاثنين) — تجميد العقود

### 2.1 `docs/evaluation.schema.json` (لمى + نورهان)
العقد (Contract) بين AI والواجهة. المخرج (انظر PDF §11.3). يجب أن يتضمن:
- `schema_version`, `predicted_score`, `max_score`, `confidence`
- `summary_ar`, `breakdown[]` (item_id, title, page_refs, max, awarded, status, severity, evidence, why_lost_ar, ta_rule, fix_steps_ar)
- `strengths_ar`, `resubmission_checklist_ar`, `limitations_ar`
- **ممنوع:** أي حقل `solution_code` / `full_answer` / `correct_circuit`.

### 2.2 `docs/openapi.yaml` v0 (الليدر + جنان + صالح)
نقاط النهاية (انظر PDF §10.1). 14 endpoint. استخدام mock server لاحقاً.

### 2.3 `docs/persona.schema.json` (لمى)
انظر PDF §11.2.

### 2.4 Supabase Project (جنان + صالح)
- إنشاء project + DB.
- Buckets: `manuals`, `submissions`, `sources`.
- صلاحيات أولية (RLS لاحقاً).

### 2.5 Scaffold (عبد الرحمن + عبد العزيز)
- Frontend: `npx create-next-app@latest frontend --typescript --tailwind --app`
- Backend: FastAPI skeleton + `pyproject.toml` + health endpoint.

**Deliverable Day 2:** 3 schemas + OpenAPI + Supabase project + scaffolds (build يمر).

---

## Day 3 (الثلاثاء) — عينات + تصميم + Ingestion

### 3.1 جمع 5 عينات (نورهان + جنان + الجميع)
لكل عينة مجلد: `samples/golden-set/case_01/`
```
case_01/
  manual.pdf
  submission.pdf
  persona.json
  human_score.txt   # إن توفر
  notes.md          # ملاحظات المعيد (إن توفرت)
```
- إخفاء الأسماء/الأرقام الجامعية.
- 3 معامل مختلفة على الأقل (منطق/دوائر/برمجة).
- 1-2 "ضعيف" + 1-2 "جيد" + 1 "متوسط".

### 3.2 Wireframes (بتول)
4 شاشات: Onboarding، Wizard (3 خطوات)، Result، Persona Builder. Figma.

### 3.3 Ingestion PDF (عبد العزيز)
- PyMuPDF: نص + صور صفحات (150-200 DPI).
- كشف Scanned (إذا نص < 50 حرف/صفحة).
- اختبار على 2 عينات.

### 3.4 Threat Model v0 (صالح)
`docs/threat-model.md` — انظر PDF §13.1.

### 3.5 DB Schema v0 (جنان)
migrations skeleton (Alembic).

### 3.6 CLI `grade.py` skeleton (نورهان)
- يقرأ manual.pdf + submission.pdf.
- يرسل للـ AI (mock أو real).
- يطبع JSON.
- Prompt v0 + Schema v0.

### 3.7 Mock server (عبد الرحمن)
من OpenAPI (Prism أو MSW) حتى لا ينتظر الباكند.

### 3.8 Benchmark plan (لمى)
قائمة 2-3 موديلات + خطة قياس (MAE، JSON validity، cost، latency).

**Deliverable Day 3:** 5 عينات + Wireframes + Ingestion يعمل + Threat Model + DB skeleton + CLI skeleton + Mock server + Benchmark plan.

---

## Gate 0 ( نهاية 72 ساعة)
- [ ] مستودع + Board + CI skeleton
- [ ] 3 schemas + OpenAPI v0 مجمّدة
- [ ] 5 عينات حقيقية (مجلدات)
- [ ] Ingestion PDF يعمل على 2 عينات
- [ ] CLI `grade.py` يطبع JSON (حتى لو mock)
- [ ] Wireframes 4 شاشات
- [ ] Threat Model v0

**إذا لم تُستوفَ Gate 0: لا تنتقل للأسبوع 1.** عالجوا النقص أولاً.

---

## ملاحظات
- **لا feature code** قبل تجميد العقود (Day 2).
- **لا UI polishing** قبل أن يعمل CLI (Week 1).
- كل PR يُربط بـ Issue في Board.
- Daily standup 15 دقيقة: ماذا أنجزت؟ ماذا بعد؟ ما العائق؟
