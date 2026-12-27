import type { SavedEvaluation } from "./types";

const KEY = "ta-mind:evaluations:v1";
const DEVICE_KEY = "ta-mind:device-id:v1";
const MAX_ITEMS = 20;

let memoryDeviceId = "";

function hasWindow(): boolean {
  return typeof window !== "undefined";
}

function randomToken(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}-${Math.random().toString(36).slice(2, 10)}`;
}

/**
 * Stable anonymous device id (for the relay's daily per-device limit).
 * Lives in localStorage only — no personal data. Falls back to memory if storage is blocked.
 */
export function getDeviceId(): string {
  if (!hasWindow()) return "";
  try {
    let id = window.localStorage.getItem(DEVICE_KEY);
    if (!id) {
      id = `dev-${randomToken()}`;
      window.localStorage.setItem(DEVICE_KEY, id);
    }
    return id;
  } catch {
    if (!memoryDeviceId) memoryDeviceId = `dev-${randomToken()}`;
    return memoryDeviceId;
  }
}

export function listEvaluations(): SavedEvaluation[] {
  if (!hasWindow()) return [];
  try {
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return [];
    const data: unknown = JSON.parse(raw);
    return Array.isArray(data) ? (data as SavedEvaluation[]) : [];
  } catch {
    return [];
  }
}

export function getEvaluationById(id: string): SavedEvaluation | null {
  return listEvaluations().find((e) => e.id === id) ?? null;
}

export function saveEvaluation(record: SavedEvaluation): void {
  if (!hasWindow()) return;
  const rest = listEvaluations().filter((e) => e.id !== record.id);
  const next = [record, ...rest].slice(0, MAX_ITEMS);
  try {
    window.localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    // التخزين ممتلئ أو محجوب — النتيجة تبقى ظاهرة في الصفحة الحالية على الأقل
  }
}

export function deleteEvaluation(id: string): void {
  if (!hasWindow()) return;
  const next = listEvaluations().filter((e) => e.id !== id);
  try {
    window.localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    /* ignore */
  }
}

export function clearEvaluations(): void {
  if (!hasWindow()) return;
  try {
    window.localStorage.removeItem(KEY);
  } catch {
    /* ignore */
  }
}

export function newEvaluationId(): string {
  return `ev-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`;
}
