"use client";

import { useState } from "react";

export default function NewEvaluation() {
  const [step, setStep] = useState(1);
  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-bold text-navy mb-6">تقييم جديد</h1>
      <div className="mb-6 flex gap-2">
        {[1, 2, 3].map((s) => (
          <div key={s} className={`h-2 flex-1 rounded ${s <= step ? "bg-teal" : "bg-slate-200"}`} />
        ))}
      </div>
      {step === 1 && (
        <section>
          <h2 className="font-semibold mb-2">1. السياق</h2>
          <p className="text-slate-600 mb-4">اختر المساق والمعيد (أو أدخل أسلوب المعيد).</p>
          <input className="w-full border rounded p-2 mb-2" placeholder="اسم المساق" />
          <input className="w-full border rounded p-2 mb-2" placeholder="اسم المعيد" />
          <textarea className="w-full border rounded p-2" placeholder="قواعد مخصصة (اختياري)" rows={4} />
        </section>
      )}
      {step === 2 && (
        <section>
          <h2 className="font-semibold mb-2">2. ملف المعيد (Lab Manual)</h2>
          <input type="file" accept=".pdf,image/*" className="w-full" />
        </section>
      )}
      {step === 3 && (
        <section>
          <h2 className="font-semibold mb-2">3. تسليم الطالب</h2>
          <input type="file" accept=".pdf" className="w-full mb-2" />
          <input type="file" multiple className="w-full" />
        </section>
      )}
      <div className="mt-6 flex justify-between">
        <button onClick={() => setStep(Math.max(1, step - 1))} className="rounded border px-4 py-2">السابق</button>
        <button onClick={() => setStep(Math.min(3, step + 1))} className="rounded bg-teal px-4 py-2 text-white">التالي</button>
      </div>
    </main>
  );
}
