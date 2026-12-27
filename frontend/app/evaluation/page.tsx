"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ScoreRing } from "@/components/score-ring";
import { IssueCard } from "@/components/issue-card";
import { formatDateTime, formatDuration, providerLabel } from "@/lib/format";
import { getEvaluationById } from "@/lib/storage";
import type { SavedEvaluation } from "@/lib/types";

const confidenceMeta: Record<string, { label: string; cls: string }> = {
  high: { label: "ثقة عالية", cls: "bg-green-100 text-green-700" },
  medium: { label: "ثقة متوسطة", cls: "bg-amber-100 text-amber-800" },
  low: { label: "ثقة منخفضة", cls: "bg-red-100 text-red-700" },
};

const statusBadge: Record<string, { label: string; cls: string }> = {
  complete: { label: "مكتمل", cls: "bg-green-100 text-green-700" },
  partial: { label: "جزئي", cls: "bg-amber-100 text-amber-800" },
  missing: { label: "ناقص", cls: "bg-red-100 text-red-700" },
  unverified: { label: "غير مُتحقق", cls: "bg-slate-100 text-slate-600" },
};

function EvaluationContent() {
  const searchParams = useSearchParams();
  const id = searchParams.get("id") ?? "";
  const [record, setRecord] = useState<SavedEvaluation | null | undefined>(undefined);

  useEffect(() => {
    if (!id) {
      setRecord(null);
      return;
    }
    setRecord(getEvaluationById(id));
  }, [id]);

  if (record === undefined) {
    return <main className="p-8 text-center text-slate-600">جارٍ التحميل…</main>;
  }

  if (record === null) {
    return (
      <main className="mx-auto max-w-xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold text-navy">لم يتم العثور على التقييم</h1>
        <p className="mt-3 text-sm leading-relaxed text-slate-600">
          التقييمات في نسخة MVP محفوظة في متصفحك فقط (localStorage)، لذا قد يكون هذا التقييم
          مُسح أو فُتح من متصفح/جهاز آخر.
        </p>
        <div className="mt-6 flex justify-center gap-3">
          <Link href="/new" className="rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white">
            تقييم جديد
          </Link>
          <Link href="/dashboard" className="rounded-lg border border-slate-300 px-5 py-2.5 text-sm font-semibold">
            لوحة التحكم
          </Link>
        </div>
      </main>
    );
  }

  const { result, usage, metadata, guardrail_problems } = record.response;
  const items = result.breakdown ?? [];
  const conf = confidenceMeta[result.confidence] ?? { label: result.confidence, cls: "bg-slate-100 text-slate-600" };
  const model = typeof usage?.model === "string" ? usage.model : undefined;
  const pages = typeof metadata?.page_count === "number" ? (metadata.page_count as number) : undefined;
  const issues = items.filter((i) => i.status !== "complete");
  const complete = items.filter((i) => i.status === "complete");

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:p-8">
      {/* الترويسة */}
      <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy">نتيجة التقييم</h1>
          <p className="mt-1 text-sm text-slate-600">
            {record.course} · {record.taName} · {formatDateTime(record.createdAt)}
          </p>
        </div>
        <div className="no-print flex gap-2">
          <button
            type="button"
            onClick={() => window.print()}
            className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:border-teal hover:text-teal"
          >
            طباعة / PDF
          </button>
          <Link
            href="/new"
            className="rounded-lg bg-teal px-4 py-2 text-sm font-semibold text-white hover:bg-teal/90"
          >
            تقييم جديد
          </Link>
        </div>
      </div>

      {/* الملخص + الدرجة */}
      <div className="mb-6 grid grid-cols-1 gap-6 md:grid-cols-3">
        <div className="flex flex-col items-center justify-center rounded-2xl border bg-white p-6 shadow-sm">
          <ScoreRing score={result.predicted_score ?? 0} max={result.max_score ?? 10} />
          <div className="mt-3 flex flex-wrap items-center justify-center gap-2">
            <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${conf.cls}`}>{conf.label}</span>
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold text-slate-600">
              {providerLabel(model, record.providerMode)}
            </span>
          </div>
          {pages !== undefined && (
            <p className="mt-2 text-xs text-slate-500">صفحات التقرير: {pages}</p>
          )}
        </div>

        <div className="rounded-2xl border bg-white p-6 shadow-sm md:col-span-2">
          <h2 className="mb-2 text-base font-bold text-navy">الخلاصة</h2>
          <p className="leading-relaxed text-slate-700">{result.summary_ar}</p>

          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {result.strengths_ar?.length > 0 && (
              <div className="rounded-xl bg-green-50 px-4 py-3">
                <b className="text-sm text-green-800">نقاط القوة</b>
                <ul className="mt-1 list-disc space-y-1 pr-5 text-sm text-green-900">
                  {result.strengths_ar.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}
            {result.limitations_ar?.length > 0 && (
              <div className="rounded-xl bg-slate-50 px-4 py-3">
                <b className="text-sm text-slate-700">قيود التقييم</b>
                <ul className="mt-1 list-disc space-y-1 pr-5 text-sm text-slate-600">
                  {result.limitations_ar.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* جدول البنود */}
      <section className="mb-8">
        <h2 className="mb-3 text-lg font-bold text-navy">تفصيل الدرجات حسب البنود</h2>
        <div className="overflow-x-auto rounded-2xl border bg-white shadow-sm">
          <table className="w-full text-right text-sm">
            <thead className="bg-slate-50 text-xs text-slate-600">
              <tr>
                <th className="px-4 py-2.5 font-semibold">البند</th>
                <th className="px-3 py-2.5 font-semibold">الصفحات</th>
                <th className="px-3 py-2.5 font-semibold">الدرجة</th>
                <th className="px-3 py-2.5 font-semibold">الحالة</th>
              </tr>
            </thead>
            <tbody>
              {items.map((it) => {
                const sb = statusBadge[it.status] ?? { label: it.status, cls: "bg-slate-100 text-slate-600" };
                return (
                  <tr key={it.item_id} className="border-t">
                    <td className="px-4 py-2.5 font-medium text-navy">{it.title}</td>
                    <td className="px-3 py-2.5 text-slate-600">{it.page_refs?.length ? it.page_refs.join("، ") : "—"}</td>
                    <td className="whitespace-nowrap px-3 py-2.5 font-semibold text-navy">
                      <span dir="ltr" className="inline-block">
                        {it.awarded} / {it.max}
                      </span>
                    </td>
                    <td className="px-3 py-2.5">
                      <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${sb.cls}`}>{sb.label}</span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* الملاحظات التفصيلية */}
      {issues.length > 0 && (
        <section className="mb-8">
          <h2 className="mb-3 text-lg font-bold text-navy">
            الملاحظات التفصيلية وخطوات الإصلاح ({issues.length})
          </h2>
          <div className="space-y-4">
            {issues.map((it) => (
              <IssueCard key={it.item_id} issue={it} />
            ))}
          </div>
        </section>
      )}

      {complete.length > 0 && (
        <section className="mb-8">
          <h2 className="mb-3 text-lg font-bold text-navy">بنود مكتملة ({complete.length})</h2>
          <div className="space-y-4">
            {complete.map((it) => (
              <IssueCard key={it.item_id} issue={it} />
            ))}
          </div>
        </section>
      )}

      {/* قائمة إعادة التسليم */}
      {result.resubmission_checklist_ar?.length > 0 && (
        <section className="print-break-avoid mb-8 rounded-2xl border border-amber-200 bg-amber-50 p-6">
          <h2 className="mb-3 text-lg font-bold text-amber-900">قائمة إعادة التسليم</h2>
          <ol className="list-decimal space-y-1.5 pr-5 text-sm text-amber-950">
            {result.resubmission_checklist_ar.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ol>
        </section>
      )}

      {/* تنبيهات الجودة */}
      {guardrail_problems?.length > 0 && (
        <section className="mb-8 rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-800">
          <b>تنبيهات الجودة (Guardrails):</b>
          <ul className="mt-1 list-disc pr-5">
            {guardrail_problems.map((p, i) => (
              <li key={i}>{p}</li>
            ))}
          </ul>
        </section>
      )}

      {/* التفاصيل التقنية */}
      <details className="no-print rounded-2xl border bg-white p-4 text-sm text-slate-600">
        <summary className="cursor-pointer font-semibold text-navy">تفاصيل تقنية</summary>
        <dl className="mt-3 grid gap-x-6 gap-y-1.5 sm:grid-cols-2">
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>المزوّد / النموذج</dt>
            <dd className="font-medium text-slate-800" dir="ltr">{model || "—"}</dd>
          </div>
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>زمن الاستجابة</dt>
            <dd className="font-medium text-slate-800">{formatDuration(usage?.latency_ms)}</dd>
          </div>
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>رموز الإدخال / الإخراج</dt>
            <dd className="font-medium text-slate-800">
              {usage?.prompt_tokens ?? "—"} / {usage?.output_tokens ?? "—"}
            </dd>
          </div>
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>ملف المعيد</dt>
            <dd className="truncate font-medium text-slate-800" dir="ltr" title={record.manualName}>{record.manualName}</dd>
          </div>
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>تقرير الطالب</dt>
            <dd className="truncate font-medium text-slate-800" dir="ltr" title={record.submissionName}>{record.submissionName}</dd>
          </div>
          <div className="flex justify-between gap-2 border-b border-dashed py-1">
            <dt>schema</dt>
            <dd className="font-medium text-slate-800" dir="ltr">{result.schema_version}</dd>
          </div>
        </dl>
      </details>

      <p className="mt-6 text-center text-xs text-slate-400">
        تقييم استرشادي يساعدك على رفع جودة تقريرك قبل التسليم — لا يحلّ التقرير بدلاً عنك.
      </p>
    </main>
  );
}

export default function EvaluationPage() {
  return (
    <Suspense fallback={<main className="p-8 text-center text-slate-600">جارٍ التحميل…</main>}>
      <EvaluationContent />
    </Suspense>
  );
}
