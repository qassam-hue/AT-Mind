const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function createEvaluation(submissionId: string, personaId?: string, customRules?: string) {
  const res = await fetch(`${API}/api/v1/evaluations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ submission_id: submissionId, persona_id: personaId, custom_rules: customRules }),
  });
  if (!res.ok) throw new Error("failed to create evaluation");
  return res.json();
}

export async function getEvaluation(id: string) {
  const res = await fetch(`${API}/api/v1/evaluations/${id}`);
  if (!res.ok) throw new Error("failed to fetch evaluation");
  return res.json();
}
