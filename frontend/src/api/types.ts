// ── Scenario label map ─────────────────────────────────────────────────────

const SCENARIO_LABELS: Record<string, string> = {
  regular_employee_relocation_bypass_interview_notes: "Regular Employee",
  manager_no_relocation_department_announcement: "Manager No Relocation",
  regular_employee_day2_training_department_announcement: "Regular Employee (No Relocation)",
  request_relevance_guardrail_irrelevant_email: "Request Relevance",
};

export const scenarioLabel = (id: string): string =>
  SCENARIO_LABELS[id] ?? id.split("_").slice(0, 2).map(w => w[0].toUpperCase() + w.slice(1)).join(" ");

// ── HR Onboarding types ────────────────────────────────────────────────────

export interface HRScenario {
  id: string;
  description: string;
  email_count: number;
  candidate_number?: string;
  requisition_number?: string;
  workday_key?: string;
  service_desk_tickets?: string[];
  orientation_events?: string[];
  email_types?: string[];
}

export interface HRManagerOutput {
  summary?: string;
  status: string;
  email_type?: string;
  actions: string[];
  gaps: string[];
  escalation_summary?: string;
}

export interface TokenUsageSummary {
  input: number;
  output: number;
  cached: number;
  reasoning: number;
  requests: number;
}

export interface AgentTelemetrySummary {
  name: string;
  model?: string;
  token_usage: TokenUsageSummary;
  tool_usage: Record<string, number>;
  duration_seconds?: number;
}

export interface CostAnalysis {
  agents: Record<string, number>;
  tools: Record<string, number>;
  total_agent_cost: number;
  total_tool_cost: number;
  total_cost: number;
}

export interface ExecutionSummary {
  started_at: string;
  duration_seconds: number;
  totals: {
    input_tokens: number;
    output_tokens: number;
    cached_tokens: number;
    reasoning_tokens?: number;
    total_tokens: number;
    requests: number;
  };
  agents: AgentTelemetrySummary[];
  tool_usage: Record<string, number>;
  cost_analysis?: CostAnalysis;
}

export interface HRRunResponse {
  status: "completed";
  session_id: string;
  scenario: string;
  trace_id?: string;
  manager_output: HRManagerOutput;
  execution_summary?: ExecutionSummary;
}

// ── Live event types ───────────────────────────────────────────────────────

export type LiveEventType =
  | "agent_start"
  | "agent_end"
  | "tool_start"
  | "tool_end"
  | "handoff"
  | "connected"
  | "approval_required"
  | "approval_resolved"
  | "run_start"
  | "run_complete"
  | "run_error"
  | "run_stopped"
  | "guardrail_blocked";

export interface LiveEvent {
  type: LiveEventType;
  timestamp: string;
  run_mode?: "pipeline" | "manual";
  platform?: string;
  scenario?: string;
  session_id?: string;
  stage_index?: number;
  agent_name?: string;
  tool_name?: string;
  from_agent?: string;
  to_agent?: string;
  handoff_to?: string;
  input_tokens?: number;
  output_tokens?: number;
  requests?: number;
  model?: string;
  execution_summary?: ExecutionSummary;
  output?: Record<string, unknown>;
  manager_output?: HRManagerOutput;
}

export interface ActiveRunResponse {
  active: boolean;
  pipeline?: { active: boolean; run_id?: string; scenario_id?: string; started_at?: string };
  manual?:   { active: boolean; run_id?: string; scenario_id?: string; started_at?: string };
}

export interface RunStartedResponse {
  run_id: string;
  status: "running";
  scenario_id: string;
}

export interface ApprovalPayload {
  session_id: string;
  platform: string;
  scenario: string;
  severity: "P0" | "P1" | "P2" | "P3";
  escalated_actions: string[];
  approved_actions: string[];
  summary: string;
}

export interface EvalCheck {
  name: string;
  passed: boolean;
  message: string;
}

export interface EvalResult {
  passed: boolean;
  score: number;
  checks: EvalCheck[];
  summary: string;
}

export type PipelineRunResponse =
  | { status: "completed"; session_id: string; platform: string; scenario: string; result: unknown; eval?: EvalResult }
  | { status: "pending_approval"; session_id: string; platform: string; scenario: string; severity: string; escalated_actions: string[]; approved_actions: string[]; summary: string };

export interface NormalisedEvent {
  event_id: string;
  platform: string;
  event_type: string;
  timestamp: string;
  scenario: string;
  data: Record<string, unknown>;
}

export interface StatusSnapshot {
  total_events: number;
  events_by_platform: Record<string, number>;
  recent: Array<{
    event_id: string;
    event_type: string;
    platform: string;
    timestamp: string;
  }>;
  run_count?: number;
  last_run_at?: string | null;
}

export interface AgentInfo {
  name: string;
  tools: string[];
}

export interface AgentsResponse {
  agents: AgentInfo[];
  count: number;
}

export interface AuditResponse {
  platform: string;
  count: number;
  records: Array<{
    event_id: string;
    timestamp: string;
    platform: string;
    data: Record<string, unknown>;
  }>;
}

export interface DailyTotal {
  date: string;
  anthropic_tokens: number;
  openai_tokens: number;
  anthropic_cost: number;
  openai_cost: number;
}

export interface ModelMetric {
  total_tokens: number;
  total_cost: number;
}

export interface MetricsUsageResponse {
  platform: string;
  days: number;
  daily_totals: DailyTotal[];
  by_model: Record<string, ModelMetric>;
  kpis: {
    mtd_spend_usd: number;
    budget_util_pct: number;
    tokens_today: number;
    anthropic_budget: number;
    openai_budget: number;
  };
}

export interface Incident {
  incident_id: string;
  date: string;
  platform: string;
  type: string;
  severity: "P0" | "P1" | "P2" | "P3";
  title: string;
  resolved: boolean;
}

export interface MetricsIncidentsResponse {
  days: number;
  incidents: Incident[];
  uptime: {
    anthropic_pct: number;
    openai_pct: number;
    total_incidents: number;
  };
}

export interface UserMetric {
  user_id: string;
  name: string;
  email: string;
  team: string;
  department: string;
  role: string;
  profile: string;
  anthropic_tokens: number;
  anthropic_cost_usd: number;
  openai_tokens: number;
  openai_cost_usd: number;
  total_tokens: number;
  total_cost_usd: number;
  monthly_token_quota: number;
  monthly_cost_quota_usd: number;
  cost_quota_pct: number;
  token_quota_pct: number;
}

export interface MetricsUsersResponse {
  count: number;
  users: UserMetric[];
}

export interface ProjectUser {
  user_id: string;
  name: string;
}

export interface ProjectApiKey {
  key_id: string;
  platform: string;
  expiry_date: string;
  status: string;
  days_until_expiry: number | null;
}

export interface ProjectUserDetail {
  user_id: string;
  name: string;
  email: string;
  team: string;
  anthropic_tokens: number;
  anthropic_cost_usd: number;
  openai_tokens: number;
  openai_cost_usd: number;
}

export interface ProjectMetric {
  project_id: string;
  name: string;
  description: string;
  users: ProjectUser[];
  user_details: ProjectUserDetail[];
  api_keys: ProjectApiKey[];
  anthropic_tokens: number;
  anthropic_cost_usd: number;
  openai_tokens: number;
  openai_cost_usd: number;
  total_tokens: number;
  total_cost_usd: number;
}

export interface MetricsProjectsResponse {
  count: number;
  projects: ProjectMetric[];
}

// ── Manual Run Step types ──────────────────────────────────────────────────

export type ManualStepSystem = "Outlook" | "Workday" | "Mintz" | "Excel" | "ServiceNow";
export type ManualStepStatus = "pending" | "active" | "awaiting-continue" | "revealed";

export interface ManualStepTool {
  toolName: string;
  system: ManualStepSystem;
  excelFile?: string;
  firedAt?: string;
  completedAt?: string;
}

export interface ManualStep {
  id: string;
  label: string;
  description: string;
  tools: ManualStepTool[];
  status: ManualStepStatus;
}

export interface ManualRunState {
  scenarioId: string;
  steps: ManualStep[];
  currentStepIndex: number;
  revealedUpTo: number;
  runComplete: boolean;
}
