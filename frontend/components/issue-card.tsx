"use client";

type Issue = {
  item_id: string;
  title: string;
  page_refs: number[];
  max: number;
  awarded: number;
  status: string;
  severity: string;
  evidence: string;
  why_lost_ar: string;
  ta_rule: string;
  fix_steps_ar: string[];
};

const statusColor: Record<string, string> = {
  complete: "bg-green-100 text-green-700",
  partial: "bg-amber-100 text-amber-700",
  missing: "bg-red-100 text-red-700",
  unverified: "bg-slate-100 text-slate-600",
};

export function IssueCard({ issue }: { issue: Issue }) {
  return (
    <div className="rounded-lg border bg-white p-4 shadow-sm">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-semibold text-navy">{issue.title}</h3>
        <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${statusColor[issue.status] || ""}`}>
          {issue.status}
        </span>
      </div>
      <div className="text-sm text-slate-600 mb-2">
        الدرجة: {issue.awarded} / {issue.max} · الصفحات: {issue.page_refs.join(", ") || "—"} ·
        <span className="ml-1 text-xs uppercase text-slate-400">{issue.severity}</span>
      </div>
      {issue.evidence && (
        <p className="text-sm mb-1"><b>الدليل:</b> {issue.evidence}</p>
      )}
      {issue.why_lost_ar && (
        <p className="text-sm mb-1 text-red-700"><b>سبب الخصم:</b> {issue.why_lost_ar}</p>
      )}
      {issue.ta_rule && (
        <p className="text-sm mb-1 text-slate-600"><b>قاعدة المعيد:</b> {issue.ta_rule}</p>
      )}
      {issue.fix_steps_ar?.length > 0 && (
        <div className="mt-2">
          <b className="text-sm">كيف تصلحها:</b>
          <ol className="list-decimal pr-5 text-sm text-slate-700">
            {issue.fix_steps_ar.map((s, i) => <li key={i}>{s}</li>)}
          </ol>
        </div>
      )}
    </div>
  );
}
