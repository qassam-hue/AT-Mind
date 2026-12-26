export default function Home() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center p-8">
      <h1 className="text-4xl font-bold text-navy">TA-Mind</h1>
      <p className="mt-2 text-lg text-slate-600">المُعيد الإلكتروني الذكي ومُقيّم المعامل الشامل</p>
      <p className="mt-6 max-w-xl text-center text-slate-700">
        ارفع ملف المعيد + تقريرك، واحصل على تقييم مفصّل: درجة متوقعة، أسباب الخصم،
        وخطوات عملية للوصول إلى العلامة الكاملة — بدون حل جاهز.
      </p>
      <div className="mt-8 flex gap-4">
        <a href="/new" className="rounded-lg bg-teal px-6 py-3 text-white font-semibold">ابدأ تقييماً</a>
        <a href="/dashboard" className="rounded-lg border border-slate-300 px-6 py-3 font-semibold">لوحة التحكم</a>
      </div>
    </main>
  );
}
