export interface PersonaShape {
  ta_id: string;
  name: string;
  course: string;
  strictness: number;
  weights?: Record<string, number>;
  required_elements: string[];
  red_flags?: string[];
  preferences?: Record<string, string>;
  [key: string]: unknown;
}

/** شخصية المعيد التجريبية (نفس samples/personas/khaled_ltspice.json). */
export const DEMO_PERSONA: PersonaShape = {
  ta_id: "khaled_ltspice",
  name: "م. خالد",
  course: "معمل دوائر كهربائية",
  strictness: 0.8,
  weights: {
    screenshots_quality: 0.3,
    results_discussion: 0.3,
    theoretical_accuracy: 0.2,
    formatting: 0.2,
  },
  required_elements: [
    "وجود الأرضي GND في كل دائرة",
    "خلفية بيضاء لمخططات LTspice",
    "إظهار Cursor وقيم Peak-to-Peak",
    "مقارنة القيمة النظرية بالمقاسة",
    "حساب نسبة الخطأ المئوية",
  ],
  red_flags: [
    "لقطة شاشة بدون محاور أو وحدات",
    "نتيجة بدون تفسير هندسي",
    "نسخ فقرة نظرية بلا ربط بالسؤال",
  ],
  preferences: {
    discussion_style: "نقاط قصيرة",
    language: "عربي مع المصطلحات الإنجليزية",
  },
};

export function personaToFile(persona: PersonaShape, filename = "persona.json"): File {
  return new File([JSON.stringify(persona, null, 2)], filename, {
    type: "application/json",
  });
}

export type PersonaValidation =
  | { ok: true; persona: PersonaShape }
  | { ok: false; error: string };

/** تحقق مبسّط من ملف شخصية المعيد قبل إرساله للخادم. */
export function validatePersona(data: unknown): PersonaValidation {
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    return { ok: false, error: "ملف الشخصية يجب أن يكون JSON object." };
  }
  const p = data as Record<string, unknown>;
  for (const key of ["ta_id", "name", "course"] as const) {
    if (typeof p[key] !== "string" || !(p[key] as string).trim()) {
      return { ok: false, error: `حقل مطلوب ناقص في شخصية المعيد: ${key}` };
    }
  }
  if (p.required_elements !== undefined) {
    if (
      !Array.isArray(p.required_elements) ||
      !p.required_elements.every((x) => typeof x === "string")
    ) {
      return { ok: false, error: "required_elements يجب أن تكون مصفوفة نصوص." };
    }
  }
  return { ok: true, persona: p as PersonaShape };
}
