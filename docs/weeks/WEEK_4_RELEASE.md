# WEEK 4 — التثبيت والعرض (Release)

**الهدف:** منتج قابل للعرض بثقة، مع قصة واضحة وأرقام، وخطة بديلة.
**القاعدة:** لا ميزات جديدة. فقط تثبيت، أداء، توثيق، عرض.

---

## Day 1 (الأحد) — Release Candidate

### 1.1 Release Candidate (الليدر)
- تجميد `main` (branch protection).
- وسم `v1.0.0-rc1`.
- نشر staging → demo.

### 1.2 Final Bug Bash (الجميع)
- 2 часа: كل عضو يختبر كل المسارات.
- تسجيل الأخطاء في Board (P0/P1/P2).
- إصلاح P0/P1 فوراً.

### 1.3 Final Security Review (صالح)
- checklist (§13.2) مكتمل.
- incident response plan.
- backup/restore test.

---

## Day 2 (الاثنين) — Performance + Docs

### 2.1 Performance (عبد العزيز + الليدر)
- Load test (k6 أو artillery) — 10 concurrent evals.
- P95 latency < 90s.
- Memory leaks check.

### 2.2 Documentation (الجميع)
- README (setup, run, test, deploy).
- API docs (auto from FastAPI).
- `docs/RUNBOOK.md` (deploy, rollback, incident).
- `docs/MODEL_CARD.md` (لمى).
- `docs/PRIVACY.md` (صالح).

### 2.3 Demo Mode (عبد Rahman + الليدر)
- "Demo mode" toggle: uses cached results if API down.
- seed data ready.

---

## Day 3 (الأربعاء) — Presentation

### 3.1 Pitch Deck (الليدر + بتول)
- 10-12 شريحة:
  1. المشكلة
  2. الحل (TA-Mind)
  3. Demo (قبل/بعد)
  4. المعمارية
  5. التقنيات
  6. AI Engine (Two-Pass, Guardrails)
  7. النتائج (MAE, KPIs)
  8. الأمان والخصوصية
  9. الفريق
  10. خارطة الطريق
  11. Q&A

### 3.2 Demo Script (الليدر)
- 5-7 minutos.
- سيناريو: رفع manual + submission → نتيجة → إصلاح → إعادة فحص → تحسن.
- Backup: فيديو مسجّل.

### 3.3 Backup Plan
- فيديو demo (screen recording).
- staging يعمل.
- بيانات demo محفوظة locally.

---

## Day 4 (الخميس) — Final Review + Freeze

### 4.1 Final Eval Report (لمى + نورهان)
- `docs/EVAL_REPORT.md`: MAE، Top-3، hallucination، leaks، latency، cost.
- Model Card.
- Limitations & future work.

### 4.2 Final Analytics (جنان)
- أرقام نهائية للعرض.
- لوحة (screenshot) for pitch.

### 4.3 Code Freeze
- لا commits except P0 fixes.
- tag `v1.0.0`.

---

## Day 5-7 — Polish + Rehearsal

### 5.1 Visual Polish (بتول + عبد Rahman)
- consistent spacing, colors, fonts.
- empty/loading/error states.
- mobile responsive (basic).

### 5.2 Rehearsal (الجميع)
- 2 بروفة كاملة (demo + pitch).
- timing (10-12 min).
- Q&A prep (أسئلة متوقعة).

### 5.3 Final Checklist (الليدر)
- [ ] Release tagged
- [ ] Staging/demo works
- [ ] Backup video ready
- [ ] Pitch deck ready
- [ ] README + docs complete
- [ ] Security checklist complete
- [ ] Eval report ready
- [ ] All P0/P1 fixed

---

## Gate 4 ( نهاية Week 4) — العرض
- [ ] عرض حي على 5 معامل
- [ ] Pitch deck + rehearsal
- [ ] Backup plan (video + cached data)
- [ ] مستودع موثّق
- [ ] Security review complete
- [ ] Eval report + Model Card

---

## أسئلة متوقعة في Q&A (جهّزوا إجابات)
1. **"كيف تضمنون أن الدرجة صحيحة؟"** → MAE ≤1.0 على golden set، Persona مبنية على بيانات حقيقية، عرض "تقدير" مع ثقة.
2. **"هل تعطون الحل؟"** → لا. مخطط بلا حقول حل + فلتر + اختبارات. Demo يُظهر "كيف تصلح" لا "الحل".
3. **"ماذا عن الخصوصية؟"** → consent، retention 30-90 يوم، حذف عند الطلب، RLS، signed URLs.
4. **"كم تكلفة؟"** → ~$0.10-0.40 per eval، 200 eval/شهر ≈ $20-80.
5. **"لماذا لا تستخدمون DWG؟"** → صيغة مغلقة؛ نطلب DXF/PDF.
6. **"ما حدود النظام؟"** → Model Card: hallucination <5%، vision errors on tiny screenshots، TA persona subjective.
7. **"خطة ما بعد MVP؟"** → TA dashboard، بنك personas مشترك، multi-university، mobile.

---

## مخرجات Week 4
- Release `v1.0.0`
- Pitch deck + demo script + backup video
- Full documentation (README, RUNBOOK, MODEL_CARD, PRIVACY, EVAL_REPORT)
- Final analytics screenshots
- Golden set (10-20 cases) archived

## مخاطر Week 4
- **Demo fails live** → backup video + cached data.
- **Internet down** → local demo mode.
- **API outage** → fallback model + cached results.
- **Time runs out** → freeze scope (§6/§19).

---

## خلاصة (4 أسابيع)
| الأسبوع | التركيز | البوابة |
|---------|---------|---------|
| 0 | قرارات، عقود، عينات، تصميم | كل شيء جاهز للانطلاق |
| 1 | CLI تقييم + Ingestion + DB + Design | تقييم JSON على ≥2 عينات |
| 2 | API + Auth + Worker + Persona + Results UI | رحلة كاملة على staging |
| 3 | 5 معامل + إعادة تسليم + أمان + UAT | MAE + صفر تسريب حل |
| 4 | تثبيت، أداء، عرض، توثيق | Release + Demo |

**القاعدة الذهبية:** لا واجهة قبل أن يعمل محرك التقييم، ولا دمج قبل تثبيت العقد.
