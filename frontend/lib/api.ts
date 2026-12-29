import type { AppSettings, GradeResponse, ServiceStatus } from "./types";
import { getDeviceId } from "./storage";

/**
 * Base URL of the local AT-Mind server.
 * - Desktop exe / static export: "" → same-origin (FastAPI serves the UI and the API together).
 * - Dev (`next dev`): http://localhost:8000 unless NEXT_PUBLIC_API_BASE_URL is set.
 */
export const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL ??
  (process.env.NODE_ENV === "production" ? "" : "http://localhost:8000")
).replace(/\/$/, "");

export interface GradeInput {
  manual: File;
  submission: File;
  persona: File;
  customRules?: string;
  /** "" = الوضع الافتراضي (مفتاح شخصي ← Gemini، وإلا خدمة AT-Mind) — "mock" = تجريبي بدون AI */
  provider?: "gemini" | "relay" | "mock" | "";
}

async function readError(res: Response): Promise<string> {
  try {
    const data = await res.json();
    const detail = (data as { detail?: unknown })?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((d) => (d && typeof d === "object" && "msg" in d ? String((d as { msg: unknown }).msg) : JSON.stringify(d)))
        .join("؛ ");
    }
    return JSON.stringify(data);
  } catch {
    return `خطأ من الخادم (HTTP ${res.status})`;
  }
}

function localServerError(): string {
  return API_BASE
    ? `تعذّر الاتصال بخادم التقييم. تأكد أنه يعمل على ${API_BASE} ثم أعد المحاولة.`
    : "تعذّر الاتصال بخادم التقييم المحلي. أغلق التطبيق وأعد فتحه ثم حاول مجدداً.";
}

/** إرسال الملفات الثلاثة إلى POST /grade والحصول على نتيجة التقييم الكاملة. */
export async function gradeReport(input: GradeInput): Promise<GradeResponse> {
  const fd = new FormData();
  fd.append("manual", input.manual);
  fd.append("submission", input.submission);
  fd.append("persona", input.persona);
  fd.append("custom_rules", input.customRules || "");
  fd.append("provider", input.provider || "");
  fd.append("device_id", getDeviceId());

  let res: Response;
  try {
    res = await fetch(`${API_BASE}/grade`, { method: "POST", body: fd });
  } catch {
    throw new Error(localServerError());
  }
  if (!res.ok) throw new Error(await readError(res));
  return (await res.json()) as GradeResponse;
}

async function fetchJson<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { cache: "no-store", ...init });
  } catch {
    throw new Error(localServerError());
  }
  if (!res.ok) throw new Error(await readError(res));
  return (await res.json()) as T;
}

/** إعدادات الخادم المحلي (بدون المفتاح الكامل أبداً). */
export function getSettings(): Promise<AppSettings> {
  return fetchJson<AppSettings>("/settings");
}

/** حفظ أو حذف المفتاح الشخصي (سلسلة فارغة = حذف). */
export function updateSettings(patch: { gemini_api_key?: string }): Promise<AppSettings> {
  return fetchJson<AppSettings>("/settings", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
}

/** حالة الخدمة الحقيقية + فحص الخدمة الوسيطة (probe=false لتجنّب نداء الشبكة). */
export function getServiceStatus(probe = true): Promise<ServiceStatus> {
  const qs = new URLSearchParams();
  const device = getDeviceId();
  if (device) qs.set("device_id", device);
  if (!probe) qs.set("probe", "false");
  const query = qs.toString();
  return fetchJson<ServiceStatus>(`/service-status${query ? `?${query}` : ""}`);
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
