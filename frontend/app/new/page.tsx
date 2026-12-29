"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { FileField } from "@/components/file-field";
import { getSettings, gradeReport } from "@/lib/api";
import {
  DEMO_PERSONA,
  personaToFile,
  validatePersona,
  type PersonaShape,
} from "@/lib/persona";
import { newEvaluationId, saveEvaluation } from "@/lib/storage";
import type { AppSettings, SavedEvaluation } from "@/lib/types";

const STEPS = [
  { n: 1, title: "السياق", sub: "المساق وشخصية المعيد" },
  { n: 2, title: "ملف المعيد", sub: "Lab Manual (PDF)" },
  { n: 3, title: "تقرير الطالب", sub: "PDF ثم ابدأ التقييم" },
] as const;

export default function NewEvaluationPage() {
  const router = useRouter();
  const [step, setStep] = useState<1 | 2 | 3>(1);

  // 1) السياق
  const [course, setCourse] = useState("");
  const [taName, setTaName] = useState("");
  const [customRules, setCustomRules] = useState("");
  const [personaFile, setPersonaFile] = useState<File | null>(null);
  const [personaData, setPersonaData] = useState<PersonaShape | null>(null);
  const [personaError, setPersonaError] = useState<string | null>(null);
  const [useDemoPersona, setUseDemoPersona] = useState(false);

  // 2) ملف المعيد + 3) تقرير الطالب
  const [manualFile, setManualFile] = useState<File | null>(null);
  const [submissionFile, setSubmissionFile] = useState<File | null>(null);
  const [provider, setProvider] = useState<"" | "mock">("");

  // الإرسال
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const step1Valid = useMemo(
    () => course.trim().length > 0 && taName.trim().length > 0 && personaData !== null,
    [course, taName, personaData]
  );
  const step2Valid = manualFile !== null;
  const step3Valid = submissionFile !== null;

  const maxStepReached = useMemo(() => {
    if (step1Valid && step2Valid) return 3;
    if (step1Valid) return 2;
    return 1;
  }, [step1Valid, step2Valid]);

  // إعدادات الخدمة: هل يوجد محرك تقييم حقيقي مفعّل؟
  const [settingsInfo, setSettingsInfo] = useState<AppSettings | null>(null);
  const [settingsLoaded, setSettingsLoaded] = useState(false);

  useEffect(() => {
    let alive = true;
    getSettings()
      .then((s) => {
        if (!alive) return;
        setSettingsInfo(s);
        setSettingsLoaded(true);
        if (s.real_provider === "") setProvider("mock");
      })
      .catch(() => {
        if (alive) setSettingsLoaded(true);
      });
    return () => {
      alive = false;
    };
  }, []);

  const realProvider = settingsInfo?.real_provider ?? "";
  const realDisabled = settingsLoaded && realProvider === "";
  const realLabel =
    realProvider === "gemini" ? "تقييم حقيقي — Gemini بمفتاحك الشخصي" : "تقييم حقيقي — خدمة AT-Mind";
  const realHint =
    realProvider === "gemini"
      ? "تقييم بالذكاء الاصطناعي باستخدام مفتاح Gemini المحفوظ في إعداداتك."
      : realProvider === "relay"
        ? "تقييم بالذكاء الاصطناعي عبر خدمة AT-Mind (حد يومي للاستخدام)."
        : "غير متاح حالياً — لم تُضبط خدمة تقييم حقيقية.";

  function autofillFromPersona(p: PersonaShape) {
    setCourse((c) => c.trim() || p.course || "");
    setTaName((t) => t.trim() || p.name || "");
  }

  async function handlePersonaFile(file: File | null) {
    setPersonaError(null);
    if (!file) {
      setPersonaFile(null);
      setPersonaData(useDemoPersona ? DEMO_PERSONA : null);
      return;
    }
    try {
      const parsed: unknown = JSON.parse(await file.text());
      const check = validatePersona(parsed);
      if (!check.ok) {
        setPersonaFile(null);
        setPersonaData(null);
        setUseDemoPersona(false);
        setPersonaError(check.error);
        return;
      }
      setPersonaFile(file);
      setPersonaData(check.persona);
      setUseDemoPersona(false);
      autofillFromPersona(check.persona);
    } catch {
      setPersonaFile(null);
      setPersonaData(null);
      setUseDemoPersona(false);
      setPersonaError("تعذّر قراءة الملف — تأكد أنه JSON صالح.");
    }
  }

  function toggleDemoPersona(checked: boolean) {
    setPersonaError(null);
    setUseDemoPersona(checked);
    if (checked) {
      setPersonaFile(null);
      setPersonaData(DEMO_PERSONA);
      autofillFromPersona(DEMO_PERSONA);
    } else {
      setPersonaData(null);
    }
  }

  function goToStep(target: 1 | 2 | 3) {
    if (target === step) return;
    if (target > step) {
      if (step === 1 && !step1Valid) return;
      if (step === 2 && !step2Valid) return;
    }
    setSubmitError(null);
    setStep(target);
  }

  async function handleSubmit() {
    if (!personaData || !manualFile || !submissionFile || submitting) return;
    setSubmitting(true);
    setSubmitError(null);
    try {
      const personaPayload = personaFile ?? personaToFile(personaData, "persona.json");
      const response = await gradeReport({
        manual: manualFile,
        submission: submissionFile,
        persona: personaPayload,
        customRules: customRules.trim(),
        provider,
      });
      const record: SavedEvaluation = {
        id: newEvaluationId(),
        createdAt: new Date().toISOString(),
        course: course.trim() || personaData.course,
        taName: taName.trim() || personaData.name,
        providerMode: provider === "mock" ? "mock" : "auto",
        manualName: manualFile.name,
        submissionName: submissionFile.name,
        customRules: customRules.trim(),
        response,
      };
      saveEvaluation(record);
      router.push(`/evaluation?id=${record.id}`);
    } catch (e) {
      setSubmitError(e instanceof Error ? e.message : "حدث خطأ غير متوقع أثناء التقييم.");
      setSubmitting(false);
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-4 py-8 sm:p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-navy">تقييم جديد</h1>
        <p className="mt-1 text-sm text-slate-600">
          ثلاث خطوات: عرّفنا بالمعيد، ارفع ملف المعيد، ثم ارفع تقريرك واحصل على التقييم.
        </p>
      </div>

      {/* مؤشر الخطوات */}
      <ol className="mb-6 grid grid-cols-3 gap-2">
        {STEPS.map((s) => {
          const active = s.n === step;
          const done = s.n < step;
          const unlocked = s.n <= maxStepReached || s.n < step;
          return (
            <li key={s.n}>
              <button
                type="button"
                onClick={() => goToStep(s.n)}
                disabled={!unlocked || submitting}
                className={`w-full rounded-xl border px-3 py-2.5 text-right transition ${
                  active
                    ? "border-teal bg-teal/10"
                    : done
                      ? "border-teal/40 bg-white hover:bg-teal/5"
                      : "border-slate-200 bg-white opacity-70"
                } ${!unlocked ? "cursor-not-allowed" : "cursor-pointer"}`}
              >
                <span className="flex items-center gap-2">
                  <span
                    className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                      active || done ? "bg-teal text-white" : "bg-slate-200 text-slate-600"
                    }`}
                  >
                    {done ? "✓" : s.n}
                  </span>
                  <span className="min-w-0">
                    <span className="block truncate text-sm font-bold text-navy">{s.title}</span>
                    <span className="block truncate text-[11px] text-slate-500">{s.sub}</span>
                  </span>
                </span>
              </button>
            </li>
          );
        })}
      </ol>

      <section className="rounded-2xl border bg-white p-5 shadow-sm sm:p-6">
        {/* ---------------- الخطوة 1: السياق ---------------- */}
        {step === 1 && (
          <div className="space-y-5">
            <div>
              <h2 className="mb-1 text-lg font-bold text-navy">1. السياق</h2>
              <p className="text-sm text-slate-600">
                اسم المساق والمعيد يظهران في صفحة النتيجة فقط — التقييم يعتمد على شخصية المعيد
                (JSON) التي ترفعها.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="course" className="mb-1.5 block text-sm font-semibold text-navy">
                  اسم المساق <span className="text-red-500">*</span>
                </label>
                <input
                  id="course"
                  value={course}
                  onChange={(e) => setCourse(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
                  placeholder="مثال: معمل دوائر كهربائية"
                />
              </div>
              <div>
                <label htmlFor="taName" className="mb-1.5 block text-sm font-semibold text-navy">
                  اسم المعيد <span className="text-red-500">*</span>
                </label>
                <input
                  id="taName"
                  value={taName}
                  onChange={(e) => setTaName(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
                  placeholder="مثال: م. خالد"
                />
              </div>
            </div>

            <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
              <FileField
                id="persona"
                label="شخصية المعيد (persona.json) *"
                hint="ملف JSON فيه أسلوب التصحيح والمتطلبات الإلزامية — اضغط للاختيار"
                accept=".json,application/json"
                extensions={[".json"]}
                file={personaFile}
                onChange={handlePersonaFile}
                maxMb={1}
              />
              {personaError && (
                <p className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-xs font-medium text-red-700">
                  {personaError}
                </p>
              )}

              <label className="mt-4 flex cursor-pointer items-start gap-2.5 text-sm">
                <input
                  type="checkbox"
                  checked={useDemoPersona}
                  onChange={(e) => toggleDemoPersona(e.target.checked)}
                  className="mt-1 h-4 w-4 accent-teal"
                />
                <span>
                  <span className="font-semibold text-navy">استخدام شخصية المعيد التجريبية</span>
                  <span className="block text-xs text-slate-500">
                    م. خالد — معمل دوائر كهربائية (LTspice) · 5 متطلبات إلزامية · 3 علامات خطر.
                    مناسبة لتجربة التطبيق بدون ملف شخصية جاهز.
                  </span>
                </span>
              </label>

              {personaData && (
                <div className="mt-3 flex flex-wrap items-center gap-2 rounded-lg border border-teal/30 bg-white px-3 py-2 text-xs text-slate-700">
                  <span className="rounded-full bg-teal px-2 py-0.5 font-semibold text-white">
                    {personaData.name}
                  </span>
                  <span>{personaData.course}</span>
                  <span className="text-slate-400">·</span>
                  <span>الصرامة: {Math.round((personaData.strictness ?? 0) * 100)}%</span>
                  <span className="text-slate-400">·</span>
                  <span>{(personaData.required_elements ?? []).length} متطلبات إلزامية</span>
                </div>
              )}
            </div>

            <div>
              <label htmlFor="customRules" className="mb-1.5 block text-sm font-semibold text-navy">
                قواعد مخصصة (اختياري)
              </label>
              <textarea
                id="customRules"
                value={customRules}
                onChange={(e) => setCustomRules(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
                rows={3}
                placeholder="مثال: ركّز على حساب نسبة الخطأ المئوية، والنقاط القصيرة أفضل من الفقرات الطويلة."
              />
            </div>
          </div>
        )}

        {/* ---------------- الخطوة 2: ملف المعيد ---------------- */}
        {step === 2 && (
          <div className="space-y-5">
            <div>
              <h2 className="mb-1 text-lg font-bold text-navy">2. ملف المعيد (Lab Manual)</h2>
              <p className="text-sm text-slate-600">
                ارفع دليل المعمل أو ورقة التعليمات التي فيها المطلوب و Rubric الدرجات — PDF فقط،
                حتى 25 ميغابايت.
              </p>
            </div>
            <FileField
              id="manual"
              label="ملف المعيد (PDF) *"
              hint="PDF فقط · حتى 25 ميغابايت"
              accept=".pdf,application/pdf"
              extensions={[".pdf"]}
              file={manualFile}
              onChange={setManualFile}
            />
            <div className="rounded-xl bg-slate-50 px-4 py-3 text-xs leading-relaxed text-slate-600">
              <b className="text-navy">نصيحة:</b> إن كان ملف المعيد يحتوي جدول درجات (Rubric) واضحاً،
              ستكون البنود والتقييم أدق. يُقرأ النص والصفحات الممسوحة ضوئياً من الـ PDF.
            </div>
          </div>
        )}

        {/* ---------------- الخطوة 3: تقرير الطالب ---------------- */}
        {step === 3 && (
          <div className="space-y-5">
            <div>
              <h2 className="mb-1 text-lg font-bold text-navy">3. تسليم الطالب</h2>
              <p className="text-sm text-slate-600">
                ارفع تقرير المعمل بصيغة PDF — سيُقيَّم مقابل ملف المعيد وشخصية المعيد.
              </p>
            </div>
            <FileField
              id="submission"
              label="تقرير الطالب (PDF) *"
              hint="PDF فقط · حتى 25 ميغابايت"
              accept=".pdf,application/pdf"
              extensions={[".pdf"]}
              file={submissionFile}
              onChange={setSubmissionFile}
            />

            <fieldset>
              <legend className="mb-2 text-sm font-semibold text-navy">محرّك التقييم</legend>
              <div className="grid gap-2 sm:grid-cols-2">
                <label
                  className={`flex items-start gap-2.5 rounded-xl border p-3 text-sm ${
                    realDisabled
                      ? "cursor-not-allowed border-slate-200 bg-slate-50 opacity-60"
                      : provider === ""
                        ? "cursor-pointer border-teal bg-teal/5"
                        : "cursor-pointer border-slate-200 bg-white"
                  }`}
                >
                  <input
                    type="radio"
                    name="provider"
                    checked={provider === ""}
                    disabled={realDisabled}
                    onChange={() => setProvider("")}
                    className="mt-1 accent-teal"
                  />
                  <span>
                    <span className="block font-semibold text-navy">{realLabel}</span>
                    <span className="block text-xs text-slate-500">{realHint}</span>
                  </span>
                </label>
                <label
                  className={`flex cursor-pointer items-start gap-2.5 rounded-xl border p-3 text-sm ${
                    provider === "mock" ? "border-teal bg-teal/5" : "border-slate-200 bg-white"
                  }`}
                >
                  <input
                    type="radio"
                    name="provider"
                    checked={provider === "mock"}
                    onChange={() => setProvider("mock")}
                    className="mt-1 accent-teal"
                  />
                  <span>
                    <span className="block font-semibold text-navy">تجريبي — Mock</span>
                    <span className="block text-xs text-slate-500">
                      نتيجة وهمية ثابتة لاختبار الواجهة بدون استهلاك حصة الخدمة.
                    </span>
                  </span>
                </label>
              </div>
              {realDisabled && (
                <div className="mt-2 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs leading-relaxed text-amber-900">
                  <b>التقييم الحقيقي غير مفعّل حالياً</b> — الوضع التجريبي (Mock) مفعّل تلقائياً. لتفعيل
                  التقييم الحقيقي افتح{" "}
                  <Link href="/settings" className="font-semibold underline">
                    الإعدادات
                  </Link>
                  .
                </div>
              )}
            </fieldset>

            <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm">
              <b className="text-navy">ملخص ما سيُرسل:</b>
              <ul className="mt-2 space-y-1 text-slate-700">
                <li>• المساق: {course || personaData?.course || "—"}</li>
                <li>• المعيد: {taName || personaData?.name || "—"}</li>
                <li>• ملف المعيد: {manualFile?.name ?? "—"}</li>
                <li>• تقرير الطالب: {submissionFile?.name ?? "—"}</li>
                <li>• قواعد مخصصة: {customRules.trim() ? "نعم" : "لا"}</li>
              </ul>
            </div>

            {submitError && (
              <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                <b>فشل التقييم:</b> {submitError}
              </div>
            )}

            {submitting && (
              <div className="flex items-center gap-3 rounded-xl border border-teal/30 bg-teal/5 px-4 py-3 text-sm text-navy">
                <span className="h-5 w-5 shrink-0 animate-spin rounded-full border-2 border-teal border-t-transparent" />
                <span>
                  {provider === "mock"
                    ? "جارٍ تشغيل الوضع التجريبي (Mock)…"
                    : "جارٍ تحليل التقرير… قد يستغرق التقييم من 10 إلى 90 ثانية، وأول طلب بعد خمول الخدمة قد يأخذ دقيقة. لا تغلق الصفحة."}
                </span>
              </div>
            )}
          </div>
        )}

        {/* ---------------- أزرار التنقل ---------------- */}
        <div className="mt-7 flex items-center justify-between gap-3 border-t pt-5">
          <button
            type="button"
            onClick={() => goToStep(Math.max(1, step - 1) as 1 | 2 | 3)}
            disabled={step === 1 || submitting}
            className="rounded-lg border border-slate-300 px-5 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
          >
            السابق
          </button>

          {step < 3 ? (
            <button
              type="button"
              onClick={() => goToStep((step + 1) as 1 | 2 | 3)}
              disabled={step === 1 ? !step1Valid : !step2Valid}
              className="rounded-lg bg-teal px-6 py-2.5 text-sm font-semibold text-white hover:bg-teal/90 disabled:cursor-not-allowed disabled:opacity-40"
            >
              التالي
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSubmit}
              disabled={!step3Valid || submitting}
              className="inline-flex items-center gap-2 rounded-lg bg-teal px-6 py-2.5 text-sm font-semibold text-white hover:bg-teal/90 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {submitting && (
                <span className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
              )}
              {submitting ? "جارٍ التقييم…" : "ابدأ التقييم"}
            </button>
          )}
        </div>

        {step === 1 && !step1Valid && (
          <p className="mt-3 text-xs text-slate-500">
            * أكمل اسم المساق واسم المعيد واختر شخصية المعيد (أو فعّل الشخصية التجريبية) للمتابعة.
          </p>
        )}
        {step === 2 && !step2Valid && (
          <p className="mt-3 text-xs text-slate-500">* ارفع ملف المعيد (PDF) للمتابعة.</p>
        )}
      </section>
    </main>
  );
}
