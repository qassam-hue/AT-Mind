# WEEK 3 — الواجهة الكاملة وإعادة التسليم والجودة (Integration)

**الهدف:** تجربة حقيقية على 5 معامل، إغلاق حلقة إعادة التسليم، وتحسين الجودة بناءً على الأخطاء.
**القاعدة:** UAT + Security + Prompt v2.

---

## Day 1 (الأحد) — Resubmission + Compare

### 1.1 Resubmission Backend (عبد العزيز)
- `POST /api/v1/evaluations/{id}/resubmit`
- ربط `parent_submission_id`.
- مقارنة: درجة قديمة/جديدة، ملاحظات معالجة/متبقية.

### 1.2 Compare UI (عبد Rahman)
- شاشة مقارنة: فرق الدرجة، قائمة ملاحظات (✓ معالجة / ✗ متبقية).
- زر "أعدت التعديل — افحص من جديد".

### 1.3 Analytics API v1 (جنان)
- `GET /api/v1/analytics/overview`
- más الأخطاء تكراراً، متوسط الدرجات، تحسن إعادة التسليم.
- تصدير CSV.

### 1.4 Charts (عبد Rahman + جنان)
- Recharts: bar (أخطاء)، line (تحسن)، pie (توزيع statuses).

---

## Day 2 (الاثنين) — Security + Privacy

### 2.1 Security Hardening (صالح)
- فحص OWASP Top 10.
- اختبار IDOR (محاولة قراءة تقييم غيرك).
- اختبار رفع ملف خبيث (malware/PDF مسموم).
- اختبار حقن أوامر داخل PDF.
- rate limiting verification.

### 2.2 Privacy (صالح + بتول)
- صفحة "سياسة الخصوصية".
- Checkbox موافقة قبل الرفع.
- زر "حذف حسابي/بياناتي".
- retention policy (30-90 يوم).

### 2.3 Prompt Injection Tests (نورهان)
- 5 عينات خبيثة (PDF مع "تجاهل التعليمات...").
- verify: لا تسريب System Prompt، لا درجة 10/10 بلا أدلة.

---

## Day 3 (الأربعاء) — Integration Day 3

### 3.1 Prompt v2 (نورهان + لمى)
- تحليل أخطاء Week 2 (MAE، hallucination، missing evidence).
- تحسين Rubric mapping.
- Guardrail post-check (فلتر حلول).

### 3.2 E2E (الليدر + عبد Rahman)
- Playwright: register → upload → result → resubmit.
- CI: E2E on staging.

### 3.3 Monitoring (الليدر)
- Sentry integration.
- structured logs (JSON).
- dashboard: latency/cost per eval.

### 3.4 UAT (بتول)
- 3-5 طلاب (real users) على تقاريرهم.
- ملاحظات + تعديلات UX.

---

## Day 4 (الخميس) — 5 معامل + MAE

### 4.1 Golden Set Execution
- تشغيل 5 معامل (منطق/دوائر/برمجة/أوتوكاد/شبكات).
- حساب MAE (إن توفرت human scores).
- Top-3 agreement (مراجعة بشرية).

### 4.2 Cost/Latency Optimization (لمى + الليدر)
- ضغط الصور.
- caching manual.
- maybe cheaper model for Pass A.

### 4.3 Demo data (الليدر + نورهان)
- seed data for demo (2-3 casos جاهزة).
- "Demo mode" في الواجهة.

---

## Day 5-7 — Polish + Security Final

- إصلاح ملاحظات UAT.
- Accessibility (WCAG AA) — بتول.
- Security final checklist — صالح.
- Export PDF report (عبد Rahman).
- Caching + performance tuning (عبد العزيز).

---

## Gate 3 ( نهاية Week 3)
- [ ] 5 معامل حقيقية مُختبرة
- [ ] MAE محسوب (≤1.0 target)
- [ ] صفر تسريب حل (Solution Leak Rate = 0)
- [ ] Hallucination < 5%
- [ ] Resubmission compare يعمل
- [ ] E2E passes on staging
- [ ] Security checklist (OWASP) مكتمل
- [ ] UAT (3-5 طلاب) ملاحظات معالجة
- [ ] Prompt v2 موثّق + eval report

**Gate 3 fail → لا تنتقل للأسبوع 4.**

---

## مخرجات Week 3
- `backend/app/api/analytics.py`
- `frontend/app/compare/[id]/page.tsx`
- `frontend/components/charts/*`
- `tests/e2e/` (Playwright)
- Security report + Privacy page
- Prompt v2 + Eval report v2
- UAT report

## مخاطر Week 3
- **MAE > 1.0** → إصلاح Prompt + Persona + calibration.
- **Security issues** → إيقاف + إصلاح قبل المتابعة.
- **UAT يكشف مشاكل UX كبيرة** → قلّصوا النطاق، أصلحوا الحرج.
- **Scope creep** → لا ميزات جديدة، فقط إصلاح.
