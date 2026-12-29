export default function PrivacyPage() {
  return (
    <main className="mx-auto max-w-3xl px-4 py-8 sm:p-8">
      <h1 className="mb-4 text-2xl font-bold text-navy">سياسة الخصوصية</h1>

      <section className="space-y-3 leading-relaxed text-slate-700">
        <h2 className="text-lg font-semibold text-navy">ما نجمعه (نسخة MVP)</h2>
        <ul className="list-disc space-y-1 pr-5">
          <li>الملفات التي ترفعها: ملف المعيد (PDF)، تقرير الطالب (PDF)، وشخصية المعيد (JSON).</li>
          <li>القواعد المخصصة التي تكتبها (اختياري) واسم المساق/المعيد لأغراض العرض فقط.</li>
        </ul>

        <h2 className="pt-2 text-lg font-semibold text-navy">كيف تُعالَج بياناتك</h2>
        <ul className="list-disc space-y-1 pr-5">
          <li>تُرسل الملفات إلى خادم التقييم لتحليلها، ثم يُرسل نص التقرير وصوره إلى مزوّد الذكاء الاصطناعي (Gemini) للحصول على التقييم.</li>
          <li>في هذه النسخة التجريبية لا نحفظ الملفات على الخادم؛ تُحذف الملفات المؤقتة مباشرة بعد انتهاء التقييم.</li>
          <li>نتيجة التقييم تُحفظ في متصفحك فقط (localStorage) على جهازك، ويمكنك حذفها في أي وقت من لوحة التحكم.</li>
          <li>لا توجد حسابات مستخدمين ولا قاعدة بيانات في نسخة MVP.</li>
        </ul>

        <h2 className="pt-2 text-lg font-semibold text-navy">ملاحظات مهمة</h2>
        <ul className="list-disc space-y-1 pr-5">
          <li>لا ترفع ملفات تحتوي بيانات شخصية حساسة أو أسراراً لا ترغب بمشاركتها مع خدمة AI خارجية.</li>
          <li>احتفظ بنسخة من الملفات التي ترفعها إن أردت الرجوع إليها لاحقاً.</li>
        </ul>

        <h2 className="pt-2 text-lg font-semibold text-navy">التواصل</h2>
        <p>لأي استفسار: privacy@at-mind.example</p>
      </section>
    </main>
  );
}
