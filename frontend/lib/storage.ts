import type { SavedEvaluation } from "./types";

const KEY = "ta-mind:evaluations:v1";
const MAX_ITEMS = 20;

function hasWindow(): boolean {
  return typeof window !== "undefined";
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
