export function formatDateTime(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  try {
    return new Intl.DateTimeFormat("ar-EG-u-nu-latn", {
      dateStyle: "medium",
      timeStyle: "short",
      numberingSystem: "latn",
    }).format(d);
  } catch {
    return d.toLocaleString();
  }
}

export function providerLabel(model?: string, mode?: string): string {
  const m = (model || "").toLowerCase();
  if (mode === "mock" || m.includes("mock")) return "تجريبي (Mock)";
  if (m.includes("gemini")) return "Gemini";
  return model || "AI";
}

export function formatDuration(ms?: number): string {
  if (typeof ms !== "number" || !Number.isFinite(ms)) return "—";
  if (ms < 1000) return `${Math.round(ms)} ملي ثانية`;
  return `${(ms / 1000).toFixed(1)} ثانية`;
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} بايت`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} كيلوبايت`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} ميغابايت`;
}
