"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { ScoreRing } from "@/components/score-ring";
import { IssueCard } from "@/components/issue-card";
import { getEvaluation } from "@/lib/api";

export default function EvaluationPage() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    getEvaluation(id)
      .then(setData)
      .catch((e) => setError(String(e)))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <main className="p-8 text-center">جارٍ التحميل…</main>;
  if (error) return <main className="p-8 text-center text-red-600">{error}</main>;
  if (!data) return <main className="p-8 text-center">لا توجد بيانات</main>;

  const result = data.result || {};
  const items = data.items || result.breakdown || [];

  return (
    <main className="mx-auto max-w-5xl p-8">
      <h1 className="text-2xl font-bold text-navy mb-6">نتيجة التقييم</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="flex justify-center">
          <ScoreRing score={data.predicted_score ?? 0} max={data.max_score ?? 10} />
        </div>
        <div className="md:col-span-2 rounded-lg border bg-white p-6 shadow-sm">
          <p className="text-slate-700 mb-3">{result.summary_ar}</p>
          {result.strengths_ar?.length > 0 && (
            <div className="mb-3">
              <b className="text-green-700">نقاط القوة:</b>
              <ul className="list-disc pr-5 text-sm">{result.strengths_ar.map((s: string, i: number) => <li key={i}>{s}</li>)}</ul>
            </div>
          )}
          {result.limitations_ar?.length > 0 && (
            <div>
              <b className="text-slate-600">قيود:</b>
              <ul className="list-disc pr-5 text-sm text-slate-600">{result.limitations_ar.map((s: string, i: number) => <li key={i}>{s}</li>)}</ul>
            </div>
          )}
        </div>
      </div>

      <h2 className="text-xl font-semibold text-navy mb-4">تفاصيل الملاحظات</h2>
      <div className="space-y-4 mb-8">
        {items.map((it: any) => <IssueCard key={it.item_id} issue={it} />)}
      </div>

      {result.resubmission_checklist_ar?.length > 0 && (
        <div className="rounded-lg border bg-amber-50 p-6">
          <h2 className="text-lg font-semibold text-amber-800 mb-3">قائمة إعادة التسليم</h2>
          <ol className="list-decimal pr-5 space-y-1">
            {result.resubmission_checklist_ar.map((s: string, i: number) => <li key={i}>{s}</li>)}
          </ol>
        </div>
      )}
    </main>
  );
}
