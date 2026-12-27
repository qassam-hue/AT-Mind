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

/** Local server settings (GET /settings) — never contains the full personal key. */
export interface AppSettings {
  version: string;
  ai_provider: string;
  real_provider: "gemini" | "relay" | "";
  personal_key_saved: boolean;
  personal_key_hint: string | null;
  server_key_available: boolean;
  relay_configured: boolean;
  relay_url: string;
  model: string;
  max_upload_mb: number;
}

export interface RelayUsage {
  device_used: number | null;
  device_remaining: number | null;
  ip_used: number | null;
  ip_remaining: number | null;
  global_used: number | null;
  global_remaining: number | null;
}

export interface RelayLimits {
  device_daily: number;
  ip_daily: number;
  global_daily: number;
}

/** Payload of the relay's GET /relay/status (proxied by GET /service-status). */
export interface RelayStatus {
  status: string;
  service: string;
  version: string;
  gemini_configured: boolean;
  model: string;
  day: string;
  tz_offset_hours: number;
  limits: RelayLimits;
  usage: RelayUsage;
}

export interface ServiceStatus extends AppSettings {
  relay: RelayStatus | null;
  relay_error: string | null;
}
