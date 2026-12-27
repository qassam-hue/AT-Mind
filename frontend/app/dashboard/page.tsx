"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { formatDateTime, providerLabel } from "@/lib/format";
import { clearEvaluations, deleteEvaluation, listEvaluations } from "@/lib/storage";
import type { SavedEvaluation } from "@/lib/types";

function scoreColor(score: number, max: number): string {
  const pct = max > 0 ? (score / max) * 100 : 0;
  if (pct >= 80) return "text-green-700";
  if (pct >= 50) return "text-teal";
  return "text-red-600";
}

export default function DashboardPage() {
  const [items, setItems] = useState<SavedEvaluation[] | null>(null);

  useEffect(() => {
    setItems(listEvaluations());
  }, []);

  function remove(id: string) {
    deleteEvaluation(id);
    setItems(listEvaluations());
  }

  function clearAll() {
    if (!window.confirm("هل تريد مسح كل سجل التقييمات المحفوظ في هذا المتصفح؟")) return;
    clearEvaluations();
    setItems([]);
  }

  return (
    <main className="mx-auto max-w-5xl px-4 py-8 sm:p-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy">لوحة التحكم</h1>
          <p className="mt-1 text-sm text-slate-600">
            سجل التقييمات المحفوظة في هذا المتصفح (آخر 20 تقييماً).
          </p>
        </div>
        <Link href="/new" className="rounded-lg bg-teal px-4 py-2 text-sm font-semibold text-white hover:bg-teal/90">
          تقييم جديد
        </Link>
      </div>

      {items === null && <p className="text-sm text-slate-500">جارٍ التحميل…</p>}

      {items !== null && items.length === 0 && (
        <div className="rounded-2xl border bg-white p-8 text-center shadow-sm">
          <p className="text-slate-600">لا توجد تقييمات بعد.</p>
          <Link href="/new" className="mt-4 inline-block rounded-lg bg-teal px-5 py-2.5 text-sm font-semibold text-white">
            ابدأ أول تقييم
          </Link>
        </div>
      )}

      {items !== null && items.length > 0 && (
        <>
          <div className="space-y-3">
            {items.map((ev) => {
              const res = ev.response.result;
              const model = typeof ev.response.usage?.model === "string" ? ev.response.usage.model : undefined;
              const pct = res.max_score > 0 ? Math.min(100, (res.predicted_score / res.max_score) * 100) : 0;
              return (
                <div
                  key={ev.id}
                  className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border bg-white p-4 shadow-sm"
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="font-bold text-navy">{ev.course}</h2>
                      <span className="text-xs text-slate-500">· {ev.taName}</span>
                      <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-600">
                        {providerLabel(model, ev.providerMode)}
                      </span>
                    </div>
                    <p className="mt-1 text-xs text-slate-500">
                      {formatDateTime(ev.createdAt)} · <span dir="ltr">{ev.submissionName}</span>
                    </p>
                    <div className="mt-2 h-1.5 w-full max-w-xs overflow-hidden rounded-full bg-slate-100">
                      <div
                        className="h-full rounded-full bg-teal"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <div
                      dir="ltr"
                      className={`text-lg font-extrabold ${scoreColor(res.predicted_score, res.max_score)}`}
                    >
                      {res.predicted_score} <span className="text-sm font-semibold text-slate-400">/ {res.max_score}</span>
                    </div>
                    <Link
                      href={`/evaluation?id=${ev.id}`}
                      className="rounded-lg border border-teal px-3 py-1.5 text-sm font-semibold text-teal hover:bg-teal hover:text-white"
                    >
                      عرض
                    </Link>
                    <button
                      type="button"
                      onClick={() => remove(ev.id)}
                      className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-semibold text-red-600 hover:border-red-400"
                    >
                      حذف
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
          <div className="mt-5 text-left">
            <button
              type="button"
              onClick={clearAll}
              className="text-xs font-semibold text-slate-500 underline hover:text-red-600"
            >
              مسح كل السجل
            </button>
          </div>
        </>
      )}
    </main>
  );
}
