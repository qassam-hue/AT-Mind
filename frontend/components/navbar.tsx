import Link from "next/link";

export function Navbar() {
  return (
    <nav className="border-b bg-white">
      <div className="mx-auto max-w-5xl flex items-center justify-between p-4">
        <Link href="/" className="font-bold text-navy text-lg">TA-Mind</Link>
        <div className="flex gap-4 text-sm">
          <Link href="/new" className="hover:text-teal">تقييم جديد</Link>
          <Link href="/dashboard" className="hover:text-teal">لوحة التحكم</Link>
          <Link href="/privacy" className="hover:text-teal">الخصوصية</Link>
        </div>
      </div>
    </nav>
  );
}
