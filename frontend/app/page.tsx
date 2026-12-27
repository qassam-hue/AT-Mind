import Link from "next/link";

const steps = [
  {
    n: "1",
    title: "عرّفنا بالمعيد",
    desc: "اسم المساق والمعيد + شخصية المعيد (JSON) أو استخدم الشخصية التجريبية الجاهزة.",
  },
  {
    n: "2",
    title: "ارفع ملف المعيد",
    desc: "دليل المعمل أو ورقة التعليمات مع جدول الدرجات (Rubric) بصيغة PDF.",
  },
  {
    n: "3",
    title: "ارفع تقريرك واحصل على التقييم",
    desc: "درجة متوقعة، أين خسرت الدرجات ولماذا، وخطوات عملية للإصلاح — بدون حل جاهز.",
  },
];

export default function Home() {
  return (
    <main className="mx-auto flex min-h-[calc(100vh-65px)] max-w-4xl flex-col items-center justify-center px-4 py-12 text-center">
      <span className="rounded-full border border-teal/30 bg-teal/5 px-3 py-1 text-xs font-semibold text-teal">
        نسخة MVP
      </span>
      <h1 className="mt-4 text-4xl font-extrabold text-navy sm:text-5xl">TA-Mind</h1>
      <p className="mt-2 text-lg text-slate-600">المُعيد الإلكتروني الذكي ومُقيّم المعامل الشامل</p>
      <p className="mt-4 max-w-xl text-center leading-relaxed text-slate-700">
        ارفع ملف المعيد + تقريرك، واحصل على تقييم مفصّل: درجة متوقعة، أسباب الخصم، وخطوات
        عملية للوصول إلى العلامة الكاملة — <b>بدون حل جاهز</b>.
      </p>

      <div className="mt-8 flex flex-wrap justify-center gap-4">
        <Link href="/new" className="rounded-lg bg-teal px-6 py-3 font-semibold text-white hover:bg-teal/90">
          ابدأ تقييماً
        </Link>
        <Link href="/dashboard" className="rounded-lg border border-slate-300 bg-white px-6 py-3 font-semibold hover:border-teal hover:text-teal">
          لوحة التحكم
        </Link>
      </div>

      <div className="mt-12 grid w-full gap-4 text-right sm:grid-cols-3">
        {steps.map((s) => (
          <div key={s.n} className="rounded-2xl border bg-white p-5 shadow-sm">
            <span className="flex h-8 w-8 items-center justify-center rounded-full bg-teal/10 text-sm font-bold text-teal">
              {s.n}
            </span>
            <h2 className="mt-3 font-bold text-navy">{s.title}</h2>
            <p className="mt-1 text-sm leading-relaxed text-slate-600">{s.desc}</p>
          </div>
        ))}
      </div>

      <p className="mt-8 text-xs text-slate-400">
        القاعدة الذهبية: مُقيّم صارم لا حلّال · تقييماتك محفوظة في متصفحك فقط في هذه النسخة.
      </p>
    </main>
  );
}
