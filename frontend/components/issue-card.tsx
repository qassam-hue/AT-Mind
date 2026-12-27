"use client";

import type { BreakdownItem, Severity } from "@/lib/types";

const statusMeta: Record<string, { label: string; cls: string }> = {
  complete: { label: "مكتمل", cls: "bg-green-100 text-green-700" },
  partial: { label: "جزئي", cls: "bg-amber-100 text-amber-800" },
  missing: { label: "ناقص", cls: "bg-red-100 text-red-700" },
  unverified: { label: "غير مُتحقق", cls: "bg-slate-100 text-slate-600" },
};

const severityMeta: Record<Severity, { label: string; cls: string }> = {
  minor: { label: "طفيف", cls: "text-slate-500" },
  major: { label: "مؤثر", cls: "text-amber-700" },
  critical: { label: "حرج", cls: "text-red-700" },
};

const barColor: Record<string, string> = {
  complete: "bg-green-500",
  partial: "bg-amber-500",
  missing: "bg-red-500",
  unverified: "bg-slate-400",
};

export function IssueCard({ issue }: { issue: BreakdownItem }) {
  const st = statusMeta[issue.status] ?? { label: issue.status, cls: "bg-slate-100 text-slate-600" };
  const sev = severityMeta[issue.severity] ?? { label: issue.severity, cls: "text-slate-500" };
  const pct = issue.max > 0 ? Math.min(100, (issue.awarded / issue.max) * 100) : 0;

  return (
    <div className="print-break-avoid rounded-xl border bg-white p-5 shadow-sm">
      <div className="mb-3 flex flex-wrap items-start justify-between gap-2">
        <h3 className="text-base font-bold text-navy">{issue.title}</h3>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${st.cls}`}>{st.label}</span>
      </div>

      <div className="mb-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-slate-600">
        <span className="font-semibold text-navy">
          الدرجة: <span dir="ltr" className="inline-block">{issue.awarded} / {issue.max}</span>
        </span>
        <span>
          الصفحات: {issue.page_refs.length ? issue.page_refs.join("، ") : "—"}
        </span>
        <span className={`text-xs font-semibold ${sev.cls}`}>الخطورة: {sev.label}</span>
      </div>

      <div className="mb-4 h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
        <div className={`h-full rounded-full ${barColor[issue.status] ?? "bg-slate-400"}`} style={{ width: `${pct}%` }} />
      </div>

      {issue.evidence && (
        <p className="mb-2 rounded-lg bg-slate-50 px-3 py-2 text-sm text-slate-700">
          <b className="text-navy">الدليل من التقرير:</b> {issue.evidence}
        </p>
      )}
      {issue.why_lost_ar && (
        <p className="mb-2 text-sm text-red-700">
          <b>سبب الخصم:</b> {issue.why_lost_ar}
        </p>
      )}
      {issue.ta_rule && (
        <p className="mb-2 text-sm text-slate-600">
          <b className="text-navy">قاعدة المعيد:</b> {issue.ta_rule}
        </p>
      )}
      {issue.fix_steps_ar?.length > 0 && (
        <div className="mt-3 rounded-lg border border-teal/20 bg-teal/5 px-4 py-3">
          <b className="text-sm text-navy">كيف تصلحها:</b>
          <ol className="mt-1 list-decimal space-y-1 pr-5 text-sm text-slate-700">
            {issue.fix_steps_ar.map((s, i) => (
              <li key={i}>{s}</li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
