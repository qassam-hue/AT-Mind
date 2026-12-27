import type { GradeResponse } from "./types";

export const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"
).replace(/\/$/, "");

export interface GradeInput {
  manual: File;
  submission: File;
  persona: File;
  customRules?: string;
  /** "" = الوضع الافتراضي من إعدادات الخادم (Gemini) — "mock" = تجريبي بدون AI */
  provider?: "gemini" | "mock" | "";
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

/** إرسال الملفات الثلاثة إلى POST /grade والحصول على نتيجة التقييم الكاملة. */
export async function gradeReport(input: GradeInput): Promise<GradeResponse> {
  const fd = new FormData();
  fd.append("manual", input.manual);
  fd.append("submission", input.submission);
  fd.append("persona", input.persona);
  fd.append("custom_rules", input.customRules || "");
  fd.append("provider", input.provider || "");

  let res: Response;
  try {
    res = await fetch(`${API_BASE}/grade`, { method: "POST", body: fd });
  } catch {
    throw new Error(
      `تعذّر الاتصال بخادم التقييم. تأكد أنه يعمل على ${API_BASE} ثم أعد المحاولة.`
    );
  }
  if (!res.ok) throw new Error(await readError(res));
  return (await res.json()) as GradeResponse;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
