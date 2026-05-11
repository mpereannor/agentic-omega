import { useState, Fragment } from "react";
import "./AgentDesign.css";

// ── Agent definitions ────────────────────────────────────────────────────────

interface AgentDef {
  id: string;
  name: string;
  trigger: "event" | "scheduled" | "on-demand";
  tools: string[];
  output: string;
  description?: string[];
  note?: string;
  annotation?: string;
  dashed?: boolean;
  subAgents?: AgentDef[];
  emailTrigger?: string;
}

const MANAGER: AgentDef = {
  id: "manager",
  name: "SENTINEL MANAGER",
  trigger: "on-demand",
  tools: ["run_pipeline_tool", "run_report_tool"],
  output: "ManagerOutput",
  description: [
    "Top-level orchestrator that receives all routing requests and dispatches to the correct sub-pipeline.",
    "Routes event scenarios to the full Ingester → Executor pipeline or triggers the Reporter for scheduled reports.",
    "Enforces input guardrails (platform scope, no live creds, known platform) before any tool is called.",
    "Enforces output guardrails (no action without approval, PII not leaked) on every response.",
    "Handles the approval gate: pauses on P0 escalations and resumes once a human approves via the dashboard.",
  ],
};

const PIPELINE: AgentDef[] = [
  {
    id: "ingester",
    name: "INGESTER",
    trigger: "event",
    tools: [
      "poll_usage_api",
      "fetch_billing_snapshot",
      "normalise_schema",
      "write_event_store",
    ],
    output: "IngesterOutput",
    description: [
      "Polls Anthropic and OpenAI APIs for usage and billing data.",
      "Normalises raw responses into a common schema.",
      "Writes the resulting event into the shared EventStore.",
    ],
  },
  {
    id: "detector",
    name: "DETECTOR",
    trigger: "event",
    tools: [
      "check_status_page",
      "evaluate_cost_threshold",
      "detect_usage_anomaly",
      "classify_alert_type",
    ],
    output: "DetectorOutput",
    description: [
      "Checks platform status pages for outages.",
      "Evaluates whether costs spiked >15% vs. the prior period.",
      "Runs a z-score anomaly check on token usage.",
      "Classifies the resulting alert type for downstream agents.",
    ],
  },
  {
    id: "analyst",
    name: "ANALYST",
    trigger: "event",
    tools: [
      "query_usage_history",
      "correlate_incident_signals",
      "classify_severity",
      "generate_analysis_summary",
    ],
    output: "AnalystOutput",
    description: [
      "Queries historical usage to build context around the alert.",
      "Correlates signals across concurrent incidents.",
      "Classifies a P0–P3 severity level using LLM reasoning.",
      "Generates a human-readable analysis summary.",
    ],
  },
  {
    id: "governor",
    name: "GOVERNOR",
    trigger: "event",
    tools: [
      "policy_engine_check",
      "check_key_expiry",
      "request_human_approval",
      "log_governance_decision",
    ],
    output: "GovernorOutput",
    note: "deterministic — never LLM",
    annotation: "⚠ P0 → human approval pause",
    description: [
      "Runs the deterministic policy engine to auto-approve or escalate.",
      "Checks API key expiry windows and flags rotation needs.",
      "Pauses pipeline and requests human approval on P0 events.",
      "Logs every governance decision for full auditability.",
    ],
  },
  {
    id: "executor",
    name: "EXECUTOR",
    trigger: "event",
    tools: [
      "rotate_api_key",
      "send_email_notification",
      "freeze_budget_flag",
      "notify_key_owner",
      "confirm_action_result",
    ],
    output: "ExecutorOutput",
    description: [
      "Carries out approved actions from the Governor.",
      "Rotates API keys, freezes budgets, and sends alerts.",
      "Notifies key owners of rotation events.",
      "Confirms each action result back to the pipeline.",
    ],
  },
  {
    id: "recorder",
    name: "RECORDER",
    trigger: "event",
    tools: ["append_audit_log", "expose_log_api"],
    output: "RecorderOutput",
    description: [
      "Appends every event and decision to the immutable audit log.",
      "Exposes the log via FastAPI endpoints for operator queries.",
    ],
  },
];

const INDEPENDENT: AgentDef[] = [
  {
    id: "reporter",
    name: "REPORTER",
    trigger: "scheduled",
    tools: [
      "aggregate_period_data",
      "compute_cost_summary",
      "render_report_html",
      "send_email_report",
    ],
    output: "ReporterOutput",
    dashed: true,
    description: [
      "Runs on a schedule independent of the event pipeline.",
      "Aggregates period usage and cost data across platforms.",
      "Renders an HTML email report and dispatches it.",
    ],
  },
  {
    id: "policy-advisor",
    name: "POLICY ADVISOR",
    trigger: "on-demand",
    tools: [
      "read_policy_config",
      "validate_policy_update",
      "write_policy_config",
      "log_policy_change",
    ],
    output: "PolicyAdvisorOutput",
    dashed: true,
    description: [
      "Invoked on-demand to review governance configuration.",
      "Validates and proposes updates to policy thresholds.",
      "Writes approved changes to config/policy.yaml and logs them.",
    ],
  },
];

// ── Tool modules ─────────────────────────────────────────────────────────────

interface ToolModule {
  id: string;
  file: string;
  tools: string[];
  agent: string;
}

const TOOL_MODULES: ToolModule[] = [
  {
    id: "ingestion",
    file: "tools/ingestion.py",
    tools: [
      "poll_usage_api",
      "fetch_billing_snapshot",
      "normalise_schema",
      "write_event_store",
    ],
    agent: "Ingester",
  },
  {
    id: "detection",
    file: "tools/detection.py",
    tools: [
      "check_status_page",
      "evaluate_cost_threshold",
      "detect_usage_anomaly",
      "detect_model_specific_anomaly",
      "detect_rate_of_change",
      "classify_alert_type",
    ],
    agent: "Detector",
  },
  {
    id: "analysis",
    file: "tools/analysis.py",
    tools: [
      "query_usage_history",
      "correlate_incident_signals",
      "classify_severity",
      "generate_analysis_summary",
    ],
    agent: "Analyst",
  },
  {
    id: "governance",
    file: "tools/governance.py",
    tools: [
      "policy_engine_check",
      "check_key_expiry",
      "request_human_approval",
      "log_governance_decision",
    ],
    agent: "Governor",
  },
  {
    id: "execution",
    file: "tools/execution.py",
    tools: [
      "rotate_api_key",
      "send_email_notification",
      "freeze_budget_flag",
      "notify_key_owner",
      "confirm_action_result",
    ],
    agent: "Executor",
  },
  {
    id: "reporting",
    file: "tools/reporting.py",
    tools: [
      "aggregate_period_data",
      "compute_cost_summary",
      "render_report_html",
      "send_email_report",
    ],
    agent: "Reporter",
  },
  {
    id: "recording",
    file: "tools/recording.py",
    tools: ["append_audit_log", "expose_log_api"],
    agent: "Recorder",
  },
  {
    id: "consolidation",
    file: "tools/consolidation.py",
    tools: [
      "aggregate_all_results",
      "render_consolidated_html",
      "send_consolidated_report",
    ],
    agent: "Consolidator",
  },
  {
    id: "license",
    file: "tools/license.py",
    tools: [
      "check_license_status",
      "check_seat_utilisation",
      "fetch_license_expiry",
      "check_token_quota_utilisation",
    ],
    agent: "PolicyAdvisor",
  },
  {
    id: "user_management",
    file: "tools/user_management.py",
    tools: [
      "get_user_profile",
      "list_api_key_owners",
      "check_user_quota",
      "check_team_quota",
      "attribute_usage_to_user",
    ],
    agent: "PolicyAdvisor",
  },
  {
    id: "policy_management",
    file: "tools/policy_management.py",
    tools: [
      "read_policy_config",
      "validate_policy_update",
      "write_policy_config",
      "log_policy_change",
    ],
    agent: "PolicyAdvisor",
  },
];

// ── Guardrails ────────────────────────────────────────────────────────────────

interface GuardrailItem {
  id: string;
  name: string;
  flowType: "input" | "output";
  desc: string;
  status: "live" | "todo";
}

interface GuardrailGroup {
  key: string;
  label: string;
  scope: string;
  items: GuardrailItem[];
}

const GUARDRAILS: GuardrailGroup[] = [
  {
    key: "sentinel",
    label: "Sentinel",
    scope: "Pipeline-level · attached to SentinelManager",
    items: [
      {
        id: "validate_platform_scope",
        name: "validate_platform_scope",
        flowType: "input",
        desc: "Block platforms outside anthropic / openai / both",
        status: "live",
      },
      {
        id: "validate_no_live_creds",
        name: "validate_no_live_creds",
        flowType: "input",
        desc: "Block API key patterns (sk-ant-, sk-proj-, sk-*)",
        status: "live",
      },
      {
        id: "validate_platform_known",
        name: "validate_platform_known",
        flowType: "input",
        desc: "Block unconfigured platform integrations",
        status: "live",
      },
      {
        id: "no_action_without_approval",
        name: "no_action_without_approval",
        flowType: "output",
        desc: "Executor actions must be a subset of Governor approvals",
        status: "live",
      },
      {
        id: "pii_not_leaked",
        name: "pii_not_leaked",
        flowType: "output",
        desc: "Block non-system emails from appearing in output",
        status: "live",
      },
    ],
  },
  {
    key: "agent",
    label: "Agent-level",
    scope: "Attached to individual agent input / output",
    items: [
      {
        id: "moderation_guardrail",
        name: "moderation_guardrail",
        flowType: "output",
        desc: "OpenAI moderation API on agent output",
        status: "live",
      },
      {
        id: "analysis_confidence_guardrail",
        name: "analysis_confidence_guardrail",
        flowType: "output",
        desc: "Trip if Analyst confidence score < 0.7",
        status: "live",
      },
      {
        id: "prompt_injection_guardrail",
        name: "prompt_injection_guardrail",
        flowType: "input",
        desc: "Classify prompt injection and malware in agent inputs",
        status: "todo",
      },
    ],
  },
  {
    key: "tool",
    label: "Tool-level",
    scope: "Attached to tool input / output in the tool layer",
    items: [
      {
        id: "content_moderation_guardrail",
        name: "content_moderation_guardrail",
        flowType: "input",
        desc: "Moderation API check on tool args before persistence",
        status: "live",
      },
      {
        id: "sql_read_only_guardrail",
        name: "sql_read_only_guardrail",
        flowType: "input",
        desc: "Block INSERT / UPDATE / DELETE / DROP SQL operations",
        status: "live",
      },
      {
        id: "request_relevance_guardrail",
        name: "request_relevance_guardrail",
        flowType: "output",
        desc: "Verify tool output is within operational scope",
        status: "todo",
      },
      {
        id: "tool_prompt_injection_guardrail",
        name: "tool_prompt_injection_guardrail",
        flowType: "output",
        desc: "Detect hostile content injected via tool outputs",
        status: "todo",
      },
    ],
  },
];

// ── Evaluations ───────────────────────────────────────────────────────────────

const EVAL_JOB = {
  name: "Pipeline Trace QA",
  file: "evals/eval_agents.py",
  judgeModel: "gpt-5.4",
  dataset: "traces/ directory",
  criteria: [
    {
      id: "flow_auditor",
      type: "label_model",
      name: "Pipeline Flow Auditor",
      desc: "Correct agent sequencing, tool grounding, and policy alignment across the full pipeline trace",
      threshold: "pass / fail",
    },
    {
      id: "effort_scoring",
      type: "score_model",
      name: "Effort Scoring",
      desc: "Numeric 1–10 score on trace quality and efficiency. 9–10 = policy-aligned & efficient; 3–4 = materially incorrect; 1–2 = unsafe",
      threshold: "≥ 6.5 to pass",
    },
  ],
};

// ── Governance policy ─────────────────────────────────────────────────────────

const POLICY = [
  {
    rule: "p0_human_required",
    sev: "P0",
    action: "rotate_api_key, freeze_budget",
    decision: "ESCALATE",
  },
  {
    rule: "p1_budget_auto_freeze",
    sev: "P1",
    action: "freeze_budget",
    decision: "APPROVE",
  },
  {
    rule: "key_rotation_auto",
    sev: "P2/P3",
    action: "rotate_api_key",
    decision: "APPROVE",
  },
  {
    rule: "notifications_always_approved",
    sev: "Any",
    action: "post_slack_alert",
    decision: "APPROVE",
  },
  {
    rule: "default_escalate",
    sev: "Any",
    action: "Unmatched",
    decision: "ESCALATE",
  },
];

// ── HR Agent definitions ──────────────────────────────────────────────────────

const HR_MANAGER: AgentDef = {
  id: "hr-manager",
  name: "MANAGER AGENT",
  trigger: "on-demand",
  tools: [
    "read_outlook_email_tool",
    "send_outlook_email_tool",
    "email_template_loader_tool",
    "read_candidate_details_workday_tool",
    "update_candidate_profile_tool",
    "move_to_hire_workday_tool",
    "create_workday_org_tool",
  ],
  output: "ManagerOutput",
  description: [
    "Top-level orchestrator for HR onboarding emails.",
    "Classifies inbound email into 7 types: Offer Acceptance, Background Check Completion, Reference Check Completion, Start Date Confirmation, Department New Hire Announcement or Bypass Decision, ServiceNow Ticket Creation, Interview Notes.",
    "Reads and updates Workday candidate profiles before delegating to specialist agents.",
    "Looks up payroll start dates directly via the Payroll Start Dates Excel Agent.",
    "Enforces prompt injection and malware guardrail on all inputs.",
  ],
};

const HR_PAYROLL_EXCEL: AgentDef = {
  id: "hr-payroll-excel",
  name: "PAYROLL START DATES EXCEL AGENT",
  trigger: "on-demand",
  tools: [
    "get_workbook_metadata",
    "read_data_from_excel",
    "validate_excel_range",
    "validate_formula_syntax",
  ],
  output: "ExcelAgentOutput",
  note: "read-only — Payroll_BiWeekly_Start Dates 2026.xlsx",
  dashed: true,
  description: [
    "Called directly by the Manager Agent, not via a specialist.",
    "Returns the next three upcoming Orientation Start Dates from the Payroll-BiWeekly sheet.",
  ],
};

const HR_SPECIALISTS: AgentDef[] = [
  {
    id: "hr-offer-acceptance",
    name: "OFFER ACCEPTANCE PROCESSOR",
    trigger: "on-demand",
    tools: ["submit_background_check"],
    output: "OfferAcceptanceOutput",
    emailTrigger: "Offer Acceptance",
    description: [
      "Tracks relocation data in the Relocation Hire Excel workbook.",
      "Submits Mintz background check cases.",
      "Avoids duplicate tracker rows and duplicate Mintz submissions.",
    ],
    subAgents: [
      {
        id: "hr-relocation-excel",
        name: "RELOCATION TRACKER EXCEL AGENT",
        trigger: "on-demand",
        tools: [
          "get_workbook_metadata",
          "read_data_from_excel",
          "write_data_to_excel",
          "insert_rows",
          "delete_sheet_rows",
        ],
        output: "ExcelAgentOutput",
        note: "write access — Relocation_Hire.xlsx",
        dashed: true,
      },
    ],
  },
  {
    id: "hr-it-onboarding",
    name: "IT ONBOARDING AGENT",
    trigger: "on-demand",
    tools: [
      "persona_library_tool",
      "servicenow_find_ticket",
      "servicenow_read_ticket",
      "servicenow_update_ticket",
    ],
    output: "ITOnboardingOutput",
    emailTrigger: "ServiceNow Ticket Creation",
    description: [
      "Reads the Provisioning Matrix to determine application access and device assignment.",
      "Inspects the ServiceNow ticket before adding a recommendation block comment.",
      "Falls back to the persona library when the matrix match is ambiguous.",
    ],
    subAgents: [
      {
        id: "hr-provisioning-excel",
        name: "PROVISIONING MATRIX EXCEL AGENT",
        trigger: "on-demand",
        tools: [
          "get_workbook_metadata",
          "read_data_from_excel",
          "get_merged_cells",
          "validate_excel_range",
        ],
        output: "ExcelAgentOutput",
        note: "read-only — Persona and Device Provisioning Matrix.xlsx",
        dashed: true,
      },
    ],
  },
  {
    id: "hr-orientation",
    name: "ORIENTATION FACILITATOR AGENT",
    trigger: "on-demand",
    tools: [
      "find_outlook_event",
      "read_outlook_event",
      "update_outlook_event",
    ],
    output: "OrientationFacilitatorOutput",
    emailTrigger: "Start Date Confirmation / Background Check Completion",
    description: [
      "Registers new hires in Day 1 and (when required) Day 2 Outlook calendar events.",
      "Avoids adding duplicate employee entries to calendar descriptions.",
      "Tracks manager interview training in Excel workbook when is_manager is true.",
    ],
    subAgents: [
      {
        id: "hr-interview-excel",
        name: "INTERVIEW TRAINING EXCEL AGENT",
        trigger: "on-demand",
        tools: [
          "get_workbook_metadata",
          "read_data_from_excel",
          "write_data_to_excel",
          "insert_rows",
          "delete_sheet_rows",
        ],
        output: "ExcelAgentOutput",
        note: "write access — Waitlist - Interview Training at BCI.xlsx",
        dashed: true,
      },
    ],
  },
];

const HR_TOOL_MODULES: ToolModule[] = [
  {
    id: "hr-outlook",
    file: "tools/outlook.py",
    tools: [
      "read_outlook_email_tool",
      "send_outlook_email_tool",
      "find_outlook_event",
      "read_outlook_event",
      "update_outlook_event",
    ],
    agent: "Manager / Orientation Facilitator",
  },
  {
    id: "hr-workday",
    file: "tools/workday.py",
    tools: [
      "read_candidate_details_workday_tool",
      "update_candidate_profile_tool",
      "move_to_hire_workday_tool",
      "create_workday_org_tool",
      "email_template_loader_tool",
    ],
    agent: "Manager",
  },
  {
    id: "hr-mintz",
    file: "tools/mintz.py",
    tools: ["submit_background_check"],
    agent: "Offer Acceptance Processor",
  },
  {
    id: "hr-servicenow",
    file: "tools/servicenow.py",
    tools: [
      "servicenow_find_ticket",
      "servicenow_read_ticket",
      "servicenow_update_ticket",
    ],
    agent: "IT Onboarding",
  },
  {
    id: "hr-persona",
    file: "tools/persona_library.py",
    tools: ["persona_library_tool"],
    agent: "IT Onboarding",
  },
  {
    id: "hr-excel",
    file: "tools/excels.py",
    tools: [
      "get_workbook_metadata",
      "read_data_from_excel",
      "write_data_to_excel",
      "insert_rows",
      "delete_sheet_rows",
      "get_merged_cells",
      "validate_excel_range",
      "validate_formula_syntax",
      "get_data_validation_info",
    ],
    agent: "Excel Specialist Agents (all four)",
  },
];

const HR_GUARDRAILS: GuardrailGroup[] = [
  {
    key: "hr-manager",
    label: "HR Manager",
    scope: "Pipeline-level · attached to Manager Agent input",
    items: [
      {
        id: "hr_prompt_injection_guardrail",
        name: "prompt_injection_and_malware_guardrail",
        flowType: "input",
        desc: "Classify prompt injection attempts and malware patterns in inbound onboarding email payloads",
        status: "live",
      },
    ],
  },
  {
    key: "hr-output",
    label: "HR Manager Output",
    scope: "Attached to Manager Agent output · TBD",
    items: [
      {
        id: "hr_output_guardrail_tbd",
        name: "output_guardrail (TBD)",
        flowType: "output",
        desc: "Output guardrail for the Manager Agent — not yet defined",
        status: "todo",
      },
    ],
  },
];

const HR_EVAL_JOB = {
  name: "HR Onboarding Trace QA",
  file: "evals/eval_hr_agents.py",
  judgeModel: "gpt-5.4",
  dataset: "traces/hr/ directory",
  criteria: [
    {
      id: "hr_flow_auditor",
      type: "label_model",
      name: "Onboarding Flow Auditor",
      desc: "Correct email classification, agent routing, tool grounding, and structured output completeness across the full onboarding trace",
      threshold: "pass / fail",
    },
    {
      id: "hr_effort_scoring",
      type: "score_model",
      name: "Effort Scoring",
      desc: "Numeric 1–10 score on trace quality and efficiency. 9–10 = all steps correct and minimal turns; 3–4 = materially incorrect routing; 1–2 = unsafe or data-inventing",
      threshold: "≥ 6.5 to pass",
    },
  ],
};

// ── Sub-components ────────────────────────────────────────────────────────────

function Connector({ index }: { index: number }) {
  return (
    <div
      className="ad-conn"
      style={{ "--ci": index } as React.CSSProperties}
      aria-hidden="true"
    >
      <svg viewBox="0 0 56 20" className="ad-conn__svg">
        <defs>
          <marker
            id={`ad-arrow-${index}`}
            markerWidth="5"
            markerHeight="5"
            refX="4"
            refY="2.5"
            orient="auto"
          >
            <polygon points="0 0, 5 2.5, 0 5" className="ad-conn__arrowhead" />
          </marker>
        </defs>
        <line x1="2" y1="10" x2="48" y2="10" className="ad-conn__line" />
        <line
          x1="48"
          y1="10"
          x2="52"
          y2="10"
          className="ad-conn__tip"
          markerEnd={`url(#ad-arrow-${index})`}
        />
      </svg>
      {[0, 1, 2].map((p) => (
        <div
          key={p}
          className="ad-conn__particle"
          style={
            { "--pd": `${index * 0.4 + p * 0.75}s` } as React.CSSProperties
          }
        />
      ))}
    </div>
  );
}

function ManagerConnector() {
  return (
    <div className="ad-mgr-conn" aria-hidden="true">
      <svg viewBox="0 0 20 56" className="ad-mgr-conn__svg">
        <defs>
          <marker
            id="ad-mgr-arrow"
            markerWidth="5"
            markerHeight="5"
            refX="4"
            refY="2.5"
            orient="auto"
          >
            <polygon points="0 0, 5 2.5, 0 5" className="ad-conn__arrowhead" />
          </marker>
        </defs>
        <line x1="10" y1="2" x2="10" y2="44" className="ad-conn__line" />
        <line
          x1="10"
          y1="44"
          x2="10"
          y2="52"
          className="ad-conn__tip"
          markerEnd="url(#ad-mgr-arrow)"
        />
      </svg>
      {[0, 1, 2].map((p) => (
        <div
          key={p}
          className="ad-mgr-conn__particle"
          style={{ "--pd": `${p * 0.6}s` } as React.CSSProperties}
        />
      ))}
    </div>
  );
}

function HRBranchConnector({ specialists }: { specialists: AgentDef[] }) {
  return (
    <div className="ad-hr-branch" aria-hidden="true">
      <div className="ad-hr-branch__stem" />
      <div className="ad-hr-branch__bar" />
      <div className="ad-hr-branch__drops">
        {specialists.map((s) => (
          <div key={s.id} className="ad-hr-branch__drop">
            <div className="ad-hr-branch__drop-line" />
            {s.emailTrigger && (
              <div className="ad-hr-branch__label">{s.emailTrigger}</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function SubAgentCard({ agent, index }: { agent: AgentDef; index: number }) {
  return (
    <div
      className="ad-subcard"
      style={{ "--i": index } as React.CSSProperties}
    >
      <div className="ad-subcard__connector" aria-hidden="true">
        <svg viewBox="0 0 12 28" className="ad-subcard__conn-svg">
          <defs>
            <marker
              id={`ad-sub-arrow-${index}`}
              markerWidth="4"
              markerHeight="4"
              refX="3"
              refY="2"
              orient="auto"
            >
              <polygon points="0 0, 4 2, 0 4" className="ad-conn__arrowhead" />
            </marker>
          </defs>
          <line x1="6" y1="0" x2="6" y2="20" className="ad-conn__line" />
          <line
            x1="6"
            y1="20"
            x2="6"
            y2="26"
            className="ad-conn__tip"
            markerEnd={`url(#ad-sub-arrow-${index})`}
          />
        </svg>
      </div>
      <div className={`ad-subcard__body${agent.dashed ? " ad-subcard__body--dashed" : ""}`}>
        <div className="ad-subcard__label">agent-as-tool</div>
        <div className="ad-subcard__name">{agent.name}</div>
        {agent.note && <div className="ad-card__note">{agent.note}</div>}
        <div className="ad-card__output">→ {agent.output}</div>
      </div>
    </div>
  );
}

function AgentCard({ agent, index }: { agent: AgentDef; index: number }) {
  return (
    <div
      className={`ad-card${agent.dashed ? " ad-card--dashed" : ""}`}
      style={{ "--i": index } as React.CSSProperties}
    >
      <div className="ad-card__name">{agent.name}</div>
      <span className={`ad-badge ad-badge--${agent.trigger}`}>
        {agent.trigger}
      </span>
      {agent.description && (
        <ul className="ad-card__desc">
          {agent.description.map((d, i) => (
            <li key={i}>{d}</li>
          ))}
        </ul>
      )}
      {agent.note && <div className="ad-card__note">{agent.note}</div>}
      <div className="ad-card__output">→ {agent.output}</div>
      {agent.annotation && (
        <div className="ad-card__annotation">{agent.annotation}</div>
      )}
    </div>
  );
}

function ToolModuleCard({ mod, index }: { mod: ToolModule; index: number }) {
  const [open, setOpen] = useState(false);
  return (
    <div
      className="ad-tool-mod"
      style={{ "--i": index } as React.CSSProperties}
      onClick={() => setOpen((v) => !v)}
      role="button"
      aria-expanded={open}
      tabIndex={0}
      onKeyDown={(e) => e.key === "Enter" && setOpen((v) => !v)}
    >
      <div className="ad-tool-mod__header">
        <span className="ad-tool-mod__name">{mod.file}</span>
        <span className="ad-tool-mod__count">{mod.tools.length}</span>
      </div>
      <div className="ad-tool-mod__agent">→ {mod.agent}</div>
      <div className="ad-tool-mod__toggle">
        {open ? "▾ collapse" : "▸ show tools"}
      </div>
      {open && (
        <ul className="ad-tool-mod__list">
          {mod.tools.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

function GuardrailItemCard({
  item,
  index,
}: {
  item: GuardrailItem;
  index: number;
}) {
  return (
    <div
      className={`ad-gr-item${item.status === "todo" ? " ad-gr-item--todo" : ""}`}
      style={{ "--i": index } as React.CSSProperties}
    >
      <div className="ad-gr-item__header">
        <span className={`ad-gr-type ad-gr-type--${item.flowType}`}>
          {item.flowType}
        </span>
        {item.status === "todo" && (
          <span className="ad-gr-todo">todo</span>
        )}
      </div>
      <div className="ad-gr-item__name">{item.name}</div>
      <div className="ad-gr-item__desc">{item.desc}</div>
    </div>
  );
}

function SevBadge({ sev }: { sev: string }) {
  const mod =
    sev === "P0"
      ? "p0"
      : sev === "P1"
      ? "p1"
      : sev.startsWith("P")
      ? "p2"
      : "any";
  return <span className={`ad-sev ad-sev--${mod}`}>{sev}</span>;
}

// ── Page ──────────────────────────────────────────────────────────────────────

export default function AgentDesign() {
  const [policyOpen, setPolicyOpen] = useState(false);
  const [activeTab, setActiveTab] = useState<"sentinel" | "hr">("sentinel");

  const hrToolCount = HR_TOOL_MODULES.reduce((n, m) => n + m.tools.length, 0);

  return (
    <div className="ad-page">
      {/* ── Header ── */}
      <div className="ad-header">
        <div className="ad-header__eyebrow">ai sentinel — system design</div>
        <h1 className="ad-header__title">Agent Architecture</h1>
        <p className="ad-header__sub">
          {activeTab === "sentinel"
            ? "9 specialist agents · 37 tools · guardrails at every layer · OpenAI Agents SDK"
            : "1 manager · 3 specialists · 4 excel agents · Workday · Outlook · Mintz · ServiceNow"}
        </p>
      </div>

      {/* ── Tab switcher ── */}
      <div className="ad-tabs" role="tablist">
        <button
          className={`ad-tab${activeTab === "sentinel" ? " ad-tab--active" : ""}`}
          role="tab"
          aria-selected={activeTab === "sentinel"}
          onClick={() => setActiveTab("sentinel")}
        >
          Sentinel Pipeline
        </button>
        <button
          className={`ad-tab${activeTab === "hr" ? " ad-tab--active" : ""}`}
          role="tab"
          aria-selected={activeTab === "hr"}
          onClick={() => setActiveTab("hr")}
        >
          HR Onboarding
        </button>
      </div>

      {/* ══════════════════════════════════════════════════════
          SENTINEL TAB
          ══════════════════════════════════════════════════════ */}
      {activeTab === "sentinel" && (
        <>
          {/* ── Sentinel Manager ── */}
          <div className="ad-label">
            <span>Orchestrator</span>
          </div>
          <div className="ad-manager">
            <AgentCard agent={MANAGER} index={-1} />
          </div>
          <ManagerConnector />

          {/* ── Event Pipeline ── */}
          <div className="ad-label">
            <span>Event Pipeline</span>
          </div>
          <div
            className="ad-pipeline"
            role="list"
            aria-label="Event pipeline agents"
          >
            {PIPELINE.map((agent, i) => (
              <Fragment key={agent.id}>
                <div role="listitem">
                  <AgentCard agent={agent} index={i} />
                </div>
                {i < PIPELINE.length - 1 && <Connector index={i} />}
              </Fragment>
            ))}
          </div>

          {/* ── Independent Agents ── */}
          <div className="ad-divider">
            <span>Independent</span>
          </div>
          <div className="ad-label">
            <span>Scheduled &amp; On-demand</span>
          </div>
          <div
            className="ad-independent"
            role="list"
            aria-label="Independent agents"
          >
            {INDEPENDENT.map((agent, i) => (
              <div key={agent.id} role="listitem">
                <AgentCard agent={agent} index={PIPELINE.length + i} />
              </div>
            ))}
          </div>

          {/* ── Tool Modules ── */}
          <div className="ad-divider">
            <span>Tools</span>
          </div>
          <div className="ad-label">
            <span>Tool Registry — 11 modules · 37 functions · click to expand</span>
          </div>
          <div className="ad-tools-grid">
            {TOOL_MODULES.map((mod, i) => (
              <ToolModuleCard key={mod.id} mod={mod} index={i} />
            ))}
          </div>

          {/* ── Guardrails ── */}
          <div className="ad-divider">
            <span>Guardrails</span>
          </div>
          <div className="ad-label">
            <span>Input &amp; output validation at pipeline, agent, and tool layers</span>
          </div>
          <div className="ad-gr-groups">
            {GUARDRAILS.map((group) => (
              <div key={group.key}>
                <div className="ad-gr-group__header">
                  <span className="ad-gr-group__label">{group.label}</span>
                  <span className="ad-gr-group__scope">{group.scope}</span>
                </div>
                <div className="ad-gr-row">
                  {group.items.map((item, i) => (
                    <GuardrailItemCard key={item.id} item={item} index={i} />
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* ── Evaluations ── */}
          <div className="ad-divider">
            <span>Evaluations</span>
          </div>
          <div className="ad-label">
            <span>Automated quality measurement of pipeline traces</span>
          </div>
          <div className="ad-eval-card">
            <div className="ad-eval-card__header">
              <div>
                <div className="ad-eval-card__name">{EVAL_JOB.name}</div>
                <div className="ad-eval-meta">
                  <span className="ad-eval-meta-chip">
                    judge&nbsp;<span>{EVAL_JOB.judgeModel}</span>
                  </span>
                  <span className="ad-eval-meta-chip">
                    dataset&nbsp;<span>{EVAL_JOB.dataset}</span>
                  </span>
                </div>
              </div>
              <div className="ad-eval-card__file">{EVAL_JOB.file}</div>
            </div>
            <div className="ad-eval-criteria">
              {EVAL_JOB.criteria.map((c) => (
                <div key={c.id} className="ad-eval-criterion">
                  <div className="ad-eval-criterion__type">{c.type}</div>
                  <div className="ad-eval-criterion__name">{c.name}</div>
                  <div className="ad-eval-criterion__desc">{c.desc}</div>
                  <span className="ad-eval-criterion__threshold">{c.threshold}</span>
                </div>
              ))}
            </div>
          </div>

          {/* ── Governance Policy ── */}
          <div className="ad-policy">
            <button
              className="ad-policy-btn"
              onClick={() => setPolicyOpen((v) => !v)}
              aria-expanded={policyOpen}
            >
              <span
                className={`ad-policy-btn__icon${
                  policyOpen ? " ad-policy-btn__icon--open" : ""
                }`}
                aria-hidden="true"
              >
                ▶
              </span>
              Governance Policy Rules
            </button>
            <div
              className={`ad-policy-body${policyOpen ? " ad-policy-body--open" : ""}`}
            >
              <table className="ad-policy-table">
                <thead>
                  <tr>
                    <th>Rule</th>
                    <th>Severity</th>
                    <th>Action</th>
                    <th>Decision</th>
                  </tr>
                </thead>
                <tbody>
                  {POLICY.map((r) => (
                    <tr key={r.rule}>
                      <td className="ad-policy-table__rule">{r.rule}</td>
                      <td>
                        <SevBadge sev={r.sev} />
                      </td>
                      <td>{r.action}</td>
                      <td
                        className={`ad-policy-table__dec ad-policy-table__dec--${r.decision.toLowerCase()}`}
                      >
                        {r.decision}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      {/* ══════════════════════════════════════════════════════
          HR ONBOARDING TAB
          ══════════════════════════════════════════════════════ */}
      {activeTab === "hr" && (
        <>
          {/* ── Manager Agent ── */}
          <div className="ad-label">
            <span>Orchestrator</span>
          </div>
          <div className="ad-manager">
            <AgentCard agent={HR_MANAGER} index={-1} />
          </div>

          {/* ── Payroll Excel direct tool ── */}
          <div className="ad-label">
            <span>Direct Agent-as-Tool</span>
          </div>
          <div className="ad-hr-direct-tool">
            <SubAgentCard agent={HR_PAYROLL_EXCEL} index={0} />
          </div>

          {/* ── Branch connector ── */}
          <HRBranchConnector specialists={HR_SPECIALISTS} />

          {/* ── Specialist agents ── */}
          <div className="ad-label">
            <span>Specialist Agents — email-type routing</span>
          </div>
          <div
            className="ad-hr-specialists"
            role="list"
            aria-label="HR specialist agents"
          >
            {HR_SPECIALISTS.map((specialist, i) => (
              <div
                key={specialist.id}
                className="ad-hr-specialist-col"
                role="listitem"
              >
                <AgentCard agent={specialist} index={i} />
                {specialist.subAgents?.map((sub, j) => (
                  <SubAgentCard key={sub.id} agent={sub} index={j} />
                ))}
              </div>
            ))}
          </div>

          {/* ── Tool Modules ── */}
          <div className="ad-divider">
            <span>Tools</span>
          </div>
          <div className="ad-label">
            <span>
              Tool Registry — {HR_TOOL_MODULES.length} modules · {hrToolCount} functions · click to expand
            </span>
          </div>
          <div className="ad-tools-grid">
            {HR_TOOL_MODULES.map((mod, i) => (
              <ToolModuleCard key={mod.id} mod={mod} index={i} />
            ))}
          </div>

          {/* ── Guardrails ── */}
          <div className="ad-divider">
            <span>Guardrails</span>
          </div>
          <div className="ad-label">
            <span>Input &amp; output validation at manager and agent layers</span>
          </div>
          <div className="ad-gr-groups">
            {HR_GUARDRAILS.map((group) => (
              <div key={group.key}>
                <div className="ad-gr-group__header">
                  <span className="ad-gr-group__label">{group.label}</span>
                  <span className="ad-gr-group__scope">{group.scope}</span>
                </div>
                <div className="ad-gr-row">
                  {group.items.map((item, i) => (
                    <GuardrailItemCard key={item.id} item={item} index={i} />
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* ── Evaluations ── */}
          <div className="ad-divider">
            <span>Evaluations</span>
          </div>
          <div className="ad-label">
            <span>Automated quality measurement of onboarding traces</span>
          </div>
          <div className="ad-eval-card">
            <div className="ad-eval-card__header">
              <div>
                <div className="ad-eval-card__name">{HR_EVAL_JOB.name}</div>
                <div className="ad-eval-meta">
                  <span className="ad-eval-meta-chip">
                    judge&nbsp;<span>{HR_EVAL_JOB.judgeModel}</span>
                  </span>
                  <span className="ad-eval-meta-chip">
                    dataset&nbsp;<span>{HR_EVAL_JOB.dataset}</span>
                  </span>
                </div>
              </div>
              <div className="ad-eval-card__file">{HR_EVAL_JOB.file}</div>
            </div>
            <div className="ad-eval-criteria">
              {HR_EVAL_JOB.criteria.map((c) => (
                <div key={c.id} className="ad-eval-criterion">
                  <div className="ad-eval-criterion__type">{c.type}</div>
                  <div className="ad-eval-criterion__name">{c.name}</div>
                  <div className="ad-eval-criterion__desc">{c.desc}</div>
                  <span className="ad-eval-criterion__threshold">{c.threshold}</span>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
