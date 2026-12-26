export default function Dashboard() {
  return (
    <main className="mx-auto max-w-5xl p-8">
      <h1 className="text-2xl font-bold text-navy mb-6">لوحة التحكم</h1>
      <p className="text-slate-600">قائمة التسليمات والدرجات (سيتم ربطها بالـ API).</p>
      <div className="mt-6 rounded-lg border bg-white p-6 shadow-sm">
        <p className="text-slate-500">لا توجد تقييمات بعد. <a href="/new" className="text-teal underline">ابدأ تقييماً</a>.</p>
      </div>
    </main>
  );
}
