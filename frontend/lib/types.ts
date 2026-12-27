export type ItemStatus = "complete" | "partial" | "missing" | "unverified";
export type Severity = "minor" | "major" | "critical";

export interface BreakdownItem {
  item_id: string;
  title: string;
  page_refs: number[];
  max: number;
  awarded: number;
  status: ItemStatus;
  severity: Severity;
  evidence: string;
  why_lost_ar: string;
  ta_rule: string;
  fix_steps_ar: string[];
}

export interface EvaluationResult {
  schema_version: string;
  predicted_score: number;
  max_score: number;
  confidence: "low" | "medium" | "high";
  summary_ar: string;
  breakdown: BreakdownItem[];
  strengths_ar: string[];
  resubmission_checklist_ar: string[];
  limitations_ar: string[];
}

export interface UsageInfo {
  model?: string;
  latency_ms?: number;
  prompt_tokens?: number;
  output_tokens?: number;
  [key: string]: unknown;
}

export interface GradeResponse {
  result: EvaluationResult;
  guardrail_problems: string[];
  usage: UsageInfo;
  metadata: Record<string, unknown>;
}

export interface SavedEvaluation {
  id: string;
  createdAt: string;
  course: string;
  taName: string;
  providerMode: "auto" | "mock";
  manualName: string;
  submissionName: string;
  customRules: string;
  response: GradeResponse;
}
