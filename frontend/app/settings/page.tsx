"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { getServiceStatus, getSettings, updateSettings } from "@/lib/api";
import type { AppSettings, ServiceStatus } from "@/lib/types";

function realProviderLabel(real: AppSettings["real_provider"]): string {
  if (real === "gemini") return "Gemini — بمفتاح محفوظ على جهازك";
  if (real === "relay") return "خدمة AT-Mind — تقييم حقيقي بحدود يومية";
  return "غير مفعّل — الوضع التجريبي (Mock) فقط";
}

function remainingLabel(remaining: number | null | undefined): string {
  if (remaining === null || remaining === undefined) return "بلا حد";
  if (remaining <= 0) return "انتهى حد اليوم";
  return `متبقٍ ${remaining}`;
}

function UsageCard({
  title,
  used,
  remaining,
  limit,
}: {
  title: string;
  used: number | null | undefined;
  remaining: number | null | undefined;
  limit: number | undefined;
}) {
  const capped = limit !== undefined && limit >= 0;
  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50 px-4 py-3">
      <div className="text-xs font-semibold text-slate-500">{title}</div>
      <div className="mt-1 flex flex-wrap items-baseline gap-2">
        <span className="text-lg font-bold text-navy">
          {used ?? 0}
          <span className="text-sm font-semibold text-slate-400"> / {capped ? limit : "∞"}</span>
        </span>
        <span
          className={`rounded-full px-2 py-0.5 text-[11px] font-semibold ${
            remaining === 0 ? "bg-red-100 text-red-700" : "bg-teal/10 text-teal"
          }`}
        >
          {remainingLabel(remaining)}
        </span>
      </div>
    </div>
  );
}

export default function SettingsPage() {
  const [settings, setSettings] = useState<AppSettings | null>(null);
  const [settingsError, setSettingsError] = useState<string | null>(null);

  const [status, setStatus] = useState<ServiceStatus | null>(null);
  const [checking, setChecking] = useState(false);
  const [statusError, setStatusError] = useState<string | null>(null);
  const [checkedOnce, setCheckedOnce] = useState(false);

  const [keyInput, setKeyInput] = useState("");
  const [saving, setSaving] = useState(false);
  const [keyMessage, setKeyMessage] = useState<{ kind: "ok" | "err"; text: string } | null>(null);

  const loadSettings = useCallback(async (): Promise<AppSettings | null> => {
    try {
      const s = await getSettings();
      setSettings(s);
      setSettingsError(null);
      return s;
    } catch (e) {
      setSettingsError(e instanceof Error ? e.message : "تعذّر تحميل الإعدادات.");
      return null;
    }
  }, []);

  const checkService = useCallback(async () => {
    setChecking(true);
    setStatusError(null);
    try {
      const s = await getServiceStatus(true);
      setStatus(s);
      setSettings(s);
    } catch (e) {
      setStatusError(e instanceof Error ? e.message : "تعذّر فحص الخدمة.");
    } finally {
      setChecking(false);
      setCheckedOnce(true);
    }
  }, []);

  useEffect(() => {
    void loadSettings().then((s) => {
      if (s && s.relay_configured && s.real_provider === "relay") {
        void checkService();
      } else {
        setCheckedOnce(true);
      }
    });
  }, [loadSettings, checkService]);

  async function handleSaveKey(e: React.FormEvent) {
    e.preventDefault();
    const value = keyInput.trim();
    if (!value) {
      setKeyMessage({ kind: "err", text: "أدخل المفتاح أولاً." });
      return;
    }
    setSaving(true);
    setKeyMessage(null);
    try {
      const s = await updateSettings({ gemini_api_key: value });
      setSettings(s);
      setKeyInput("");
      setStatus(null);
      setStatusError(null);
      setCheckedOnce(true);
      setKeyMessage({
        kind: "ok",
        text: "تم حفظ المفتاح على جهازك — أصبح التقييم الحقيقي يعمل بمفتاحك الشخصي بدلاً من خدمة AT-Mind.",
      });
    } catch (err) {
      setKeyMessage({ kind: "err", text: err instanceof Error ? err.message : "تعذّر حفظ المفتاح." });
    } finally {
      setSaving(false);
    }
  }

  async function handleDeleteKey() {
    if (!window.confirm("هل تريد حذف المفتاح الشخصي المحفوظ على هذا الجهاز؟")) return;
    setSaving(true);
    setKeyMessage(null);
    try {
      const s = await updateSettings({ gemini_api_key: "" });
      setSettings(s);
      setStatus(null);
      setStatusError(null);
      setKeyMessage({
        kind: "ok",
        text: s.relay_configured
          ? "تم حذف المفتاح الشخصي — رجع التطبيق لاستخدام خدمة AT-Mind."
          : "تم حذف المفتاح الشخصي — لا توجد خدمة تقييم حقيقية بديلة، سيعمل الوضع التجريبي (Mock).",
      });
      if (s.relay_configured && s.real_provider === "relay") {
        await checkService();
      } else {
        setCheckedOnce(true);
      }
    } catch (err) {
      setKeyMessage({ kind: "err", text: err instanceof Error ? err.message : "تعذّر حذف المفتاح." });
    } finally {
      setSaving(false);
    }
  }

  const info: AppSettings | null = status ?? settings;
  const relay = status?.relay ?? null;
  const relayError = statusError ?? status?.relay_error ?? null;
  const relayPending = Boolean(info && info.relay_configured && info.real_provider === "relay");

  return (
    <main className="mx-auto max-w-3xl px-4 py-8 sm:p-8">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-navy">الإعدادات</h1>
        <p className="mt-1 text-sm text-slate-600">
          حالة خدمة التقييم الحقيقية والحدود اليومية، وخيار متقدم لمفتاح Gemini شخصي.
        </p>
      </div>

      {settingsError && !info && (
        <div className="mb-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          <b>تعذّر تحميل الإعدادات:</b> {settingsError}
        </div>
      )}

      {/* حالة الخدمة */}
      <section className="mb-6 rounded-2xl border bg-white p-5 shadow-sm sm:p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-navy">خدمة التقييم الحقيقي</h2>
            <p className="mt-1 text-sm text-slate-600">
              {info ? realProviderLabel(info.real_provider) : "جارٍ التحميل…"}
            </p>
          </div>
          <button
            type="button"
            onClick={() => void checkService()}
            disabled={checking || !info}
            className="rounded-lg border border-teal px-4 py-2 text-sm font-semibold text-teal hover:bg-teal hover:text-white disabled:cursor-not-allowed disabled:opacity-40"
          >
            {checking ? "جارٍ الفحص…" : "فحص الخدمة"}
          </button>
        </div>

        {info && (
          <dl className="mt-4 grid gap-x-6 gap-y-1.5 text-sm sm:grid-cols-2">
            <div className="flex justify-between gap-2 border-b border-dashed py-1">
              <dt className="text-slate-500">الإصدار</dt>
              <dd className="font-medium text-slate-800" dir="ltr">{info.version}</dd>
            </div>
            <div className="flex justify-between gap-2 border-b border-dashed py-1">
              <dt className="text-slate-500">النموذج</dt>
              <dd className="font-medium text-slate-800" dir="ltr">{info.model}</dd>
            </div>
            <div className="flex justify-between gap-2 border-b border-dashed py-1 sm:col-span-2">
              <dt className="text-slate-500">الخدمة الوسيطة (Relay)</dt>
              <dd className="truncate font-medium text-slate-800" dir="ltr" title={info.relay_url || undefined}>
                {info.relay_url || "غير مضبوطة"}
              </dd>
            </div>
          </dl>
        )}

        {checking && (
          <p className="mt-4 rounded-xl border border-teal/30 bg-teal/5 px-4 py-3 text-sm text-navy">
            جارٍ فحص الخدمة… أول فحص بعد خمول الخدمة قد يستغرق حتى دقيقتين. لا تغلق الصفحة.
          </p>
        )}

        {!checking && relayError && (
          <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            <b>تعذّر الفحص:</b> {relayError}
            <p className="mt-1 text-xs text-red-600">
              جرّب «فحص الخدمة» مرة أخرى بعد قليل — أو استخدم الوضع التجريبي (Mock) مؤقتاً.
            </p>
          </div>
        )}

        {!checking && relay && (
          <div className="mt-4 space-y-3">
            {!relay.gemini_configured && (
              <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
                الخدمة تعمل لكن مفتاح Gemini غير مضبوط على الخادم — أضف{" "}
                <code dir="ltr">GEMINI_API_KEY</code> في لوحة Render ثم أعد النشر.
              </div>
            )}
            <div className="grid gap-3 sm:grid-cols-3">
              <UsageCard
                title="حصتك اليومية (هذا الجهاز)"
                used={relay.usage.device_used}
                remaining={relay.usage.device_remaining}
                limit={relay.limits.device_daily}
              />
              <UsageCard
                title="حد الشبكة (IP)"
                used={relay.usage.ip_used}
                remaining={relay.usage.ip_remaining}
                limit={relay.limits.ip_daily}
              />
              <UsageCard
                title="سقف الخدمة العام"
                used={relay.usage.global_used}
                remaining={relay.usage.global_remaining}
                limit={relay.limits.global_daily}
              />
            </div>
            <p className="text-xs leading-relaxed text-slate-500">
              يوم الحساب حسب توقيت الخدمة: <span dir="ltr">{relay.day}</span> (UTC+
              <span dir="ltr">{relay.tz_offset_hours}</span>) — تتجدد الحدود بعد منتصف الليل.
            </p>
          </div>
        )}

        {!checking && !relay && !relayError && info && info.real_provider === "gemini" && (
          <p className="mt-4 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
            التقييم الحقيقي يعمل حالياً بمفتاح Gemini المحفوظ على جهازك (أو المفتاح المضبوط في بيئة الخادم) —
            لا تُستخدم الخدمة الوسيطة.
          </p>
        )}

        {!checking && !relay && !relayError && info && info.real_provider === "" && (
          <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
            لا توجد خدمة تقييم حقيقية مفعّلة — يعمل التطبيق حالياً بالوضع التجريبي (Mock) فقط.
            {settingsError && <span className="block text-xs">{settingsError}</span>}
          </div>
        )}

        {!checking && !relay && !relayError && relayPending && checkedOnce && (
          <p className="mt-4 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-600">
            لم يتم فحص الخدمة بعد — اضغط «فحص الخدمة».
          </p>
        )}
      </section>

      {/* المفتاح الشخصي (خيار متقدم) */}
      <section className="rounded-2xl border bg-white p-5 shadow-sm sm:p-6">
        <h2 className="text-lg font-bold text-navy">
          مفتاح Gemini الشخصي{" "}
          <span className="text-xs font-normal text-slate-500">(خيار متقدم — غير مطلوب)</span>
        </h2>
        <p className="mt-1 text-sm leading-relaxed text-slate-600">
          التطبيق يعمل افتراضياً بخدمة AT-Mind الجاهزة بدون أي مفتاح. إن أردت استخدام مفتاحك الخاص من
          Google AI Studio فاحفظه هنا — يُخزَّن على جهازك فقط ولا يُرسل لأي جهة غير Google.
        </p>

        {info?.personal_key_saved ? (
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-teal/30 bg-teal/5 px-4 py-3">
            <div className="text-sm text-navy">
              <span className="font-semibold">مفتاح محفوظ:</span>{" "}
              <span dir="ltr" className="font-mono">{info.personal_key_hint ?? "••••"}</span>
            </div>
            <button
              type="button"
              onClick={() => void handleDeleteKey()}
              disabled={saving}
              className="rounded-lg border border-red-300 px-3 py-1.5 text-sm font-semibold text-red-600 hover:border-red-400 hover:bg-red-50 disabled:opacity-40"
            >
              حذف المفتاح المحفوظ
            </button>
          </div>
        ) : (
          <form onSubmit={handleSaveKey} className="mt-4 flex flex-col gap-2 sm:flex-row">
            <input
              type="password"
              value={keyInput}
              onChange={(e) => setKeyInput(e.target.value)}
              autoComplete="off"
              spellCheck={false}
              dir="ltr"
              placeholder="AIza..."
              aria-label="مفتاح Gemini الشخصي"
              className="w-full flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal focus:ring-2 focus:ring-teal/20"
            />
            <button
              type="submit"
              disabled={saving || !keyInput.trim()}
              className="rounded-lg bg-teal px-5 py-2 text-sm font-semibold text-white hover:bg-teal/90 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {saving ? "جارٍ الحفظ…" : "حفظ المفتاح"}
            </button>
          </form>
        )}

        {keyMessage && (
          <p
            className={`mt-3 rounded-lg px-3 py-2 text-xs font-medium ${
              keyMessage.kind === "ok" ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"
            }`}
          >
            {keyMessage.text}
          </p>
        )}

        <p className="mt-3 text-xs leading-relaxed text-slate-500">
          ملاحظة: عند حفظ مفتاح شخصي يُستخدم بدلاً من خدمة AT-Mind (بدون حدود الخدمة اليومية). المفتاح يُخزَّن
          في ملف الإعدادات المحلي على جهازك (<span dir="ltr">%APPDATA%\AT-Mind\config.json</span>) ولا يظهر
          كاملاً مرة أخرى.
        </p>
      </section>

      <p className="mt-6 text-center text-xs text-slate-400">
        <Link href="/new" className="underline hover:text-teal">
          العودة إلى تقييم جديد
        </Link>
      </p>
    </main>
  );
}
