export default function PrivacyPage() {
  return (
    <main className="mx-auto max-w-3xl p-8 prose">
      <h1 className="text-2xl font-bold text-navy mb-4">سياسة الخصوصية</h1>
      <p>نحن نجمع الحد الأدنى من البيانات: البريد الإلكتروني، الاسم، والملفات التي ترفعها (ملف المعيد + تقريرك).</p>
      <h2 className="text-lg font-semibold mt-4">كيف نستخدم بياناتك</h2>
      <ul className="list-disc pr-5">
        <li>لتقديم خدمة التقييم (إرسال ملفك إلى مزود AI لتحليله).</li>
        <li>لحفظ سجل تقييماتك (حتى تتمكن من مقارنة النسخ).</li>
        <li>لا نستخدم ملفاتك لتدريب نماذج AI (إن توفر إعداد "no training").</li>
      </ul>
      <h2 className="text-lg font-semibold mt-4">الاحتفاظ والحذف</h2>
      <p>الملفات تُحفظ 30-90 يوماً. يمكنك حذف حسابك وبياناتك في أي وقت ("حذف حسابي").</p>
      <h2 className="text-lg font-semibold mt-4">الموافقة</h2>
      <p>برفع ملفك، توافق على معالجته بواسطة خدمة AI خارجية. يمكنك سحب الموافقة بحذف حسابك.</p>
      <h2 className="text-lg font-semibold mt-4">الأمان</h2>
      <p>الملفات مخزّنة في Object Storage مع روابط موقعة. لا توجد روابط عامة دائمة. كلمات المرور مُهشّرة (bcrypt).</p>
      <h2 className="text-lg font-semibold mt-4">التواصل</h2>
      <p>لأي استفسار: privacy@ta-mind.example</p>
    </main>
  );
}
