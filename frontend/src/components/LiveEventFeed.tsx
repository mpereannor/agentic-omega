import type { ReactNode } from "react";
import type { LiveEvent, ExecutionSummary, CostAnalysis } from "../api/types";

// What each agent is doing, in plain HR language
const AGENT_ACTION: Record<string, string> = {
  "Manager Agent":              "Reviewing and classifying the onboarding request",
  "Offer Acceptance Processor": "Processing offer acceptance and background check",
  "Orientation Facilitator":    "Scheduling orientation sessions and training events",
  "IT Onboarding Agent":        "Setting up IT accounts and system access",
  "Excel Specialist":           "Updating HR records and payroll files",
};

// Short name used in completion and handoff messages
const AGENT_SHORT: Record<string, string> = {
  "Manager Agent":              "Request review",
  "Offer Acceptance Processor": "Offer acceptance",
  "Orientation Facilitator":    "Orientation scheduling",
  "IT Onboarding Agent":        "IT setup",
  "Excel Specialist":           "Records update",
};

function humanise(e: LiveEvent): { text: string; subtext?: string; color: string } | null {
  switch (e.type) {
    case "tool_start":
    case "tool_end":
      return null;

    case "agent_start": {
      const action   = AGENT_ACTION[e.agent_name ?? ""] ?? (e.agent_name ?? "Processing");
      const emailTag = e.stage_index !== undefined ? `Email ${e.stage_index + 1}` : undefined;
      return { text: action + "…", subtext: emailTag, color: "var(--emerald)" };
    }

    case "agent_end": {
      const short    = AGENT_SHORT[e.agent_name ?? ""] ?? (e.agent_name ?? "Step");
      const emailTag = e.stage_index !== undefined ? `Email ${e.stage_index + 1}` : undefined;
      return { text: short + " — complete", subtext: emailTag, color: "var(--accent)" };
    }

    case "handoff": {
      const dest = e.handoff_to ? (AGENT_SHORT[e.handoff_to] ?? e.handoff_to) : "next step";
      return { text: `Handing off to ${dest}`, color: "var(--text-muted)" };
    }

    case "approval_required":
      return { text: "Action requires HR Manager approval", subtext: "Waiting for decision…", color: "var(--amber)" };

    case "approval_resolved":
      return { text: "Approval decision recorded", color: "var(--emerald)" };

    case "run_start":
      return { text: "Starting onboarding run…", color: "var(--text-muted)" };

    case "run_complete":
      return { text: "Onboarding processing complete", color: "var(--emerald)" };

    case "run_error":
      return { text: "Run failed — see logs", color: "var(--rose)" };

    case "connected":
      return { text: "Connected — live updates active", color: "var(--text-dim)" };

    default: {
      const raw  = e.type.replace(/_/g, " ");
      const text = raw.charAt(0).toUpperCase() + raw.slice(1);
      return { text, color: "var(--text-muted)" };
    }
  }
}

// ── Execution Summary Panel ────────────────────────────────────────────────

function SummaryRow({ label, value, color }: { label: string; value: string | number; color?: string }) {
  return (
    <div style={{ display: "flex", gap: 8, fontSize: 13, lineHeight: 1.7 }}>
      <span style={{ color: "var(--text-dim)", minWidth: 100 }}>{label}</span>
      <span style={{ color: color ?? "var(--text)", fontFamily: "var(--mono)" }}>{value}</span>
    </div>
  );
}

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div style={{ marginBottom: 12 }}>
      <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-dim)", fontFamily: "var(--mono)", letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 4 }}>
        {title}
      </div>
      {children}
    </div>
  );
}

function ExecutionSummaryPanel({ summary, timestamp }: { summary: ExecutionSummary; timestamp?: string }) {
  const started = summary.started_at
    ? new Date(summary.started_at).toLocaleString()
    : timestamp ? new Date(timestamp).toLocaleString() : "—";

  const totalAgentTokens = (a: ExecutionSummary["agents"][number]) =>
    (a.token_usage.input ?? 0) + (a.token_usage.output ?? 0);

  const hasTools = Object.keys(summary.tool_usage ?? {}).length > 0;

  return (
    <div
      style={{
        margin: "8px 16px",
        background: "var(--bg-surface)",
        border: "1px solid var(--border-strong)",
        borderLeft: "3px solid var(--emerald)",
        borderRadius: 6,
        padding: "14px 16px",
        fontFamily: "var(--mono)",
      }}
    >
      <div style={{ fontSize: 12, fontWeight: 700, color: "var(--emerald)", letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 12, paddingBottom: 8, borderBottom: "1px solid var(--border)" }}>
        Execution Summary
      </div>

      <Section title="Run">
        <SummaryRow label="Duration"  value={`${summary.duration_seconds?.toFixed(2) ?? "—"} seconds`} color="var(--accent)" />
        <SummaryRow label="Started"   value={started} />
      </Section>

      <Section title={`Agents (${summary.agents?.length ?? 0})`}>
        {(summary.agents ?? []).map((a, i) => (
          <div key={i} style={{ display: "flex", gap: 8, fontSize: 13, lineHeight: 1.7, paddingLeft: 8 }}>
            <span style={{ color: "var(--text-dim)" }}>–</span>
            <span style={{ color: "var(--violet)" }}>{a.name}</span>
            {a.model && <span style={{ color: "var(--text-dim)" }}>({a.model})</span>}
            <span style={{ color: "var(--text-muted)", marginLeft: "auto" }}>
              {totalAgentTokens(a).toLocaleString()} tokens · {a.token_usage.requests ?? 0} req
            </span>
          </div>
        ))}
      </Section>

      {hasTools && (
        <Section title="Tools Used">
          {Object.entries(summary.tool_usage).map(([tool, count]) => (
            <div key={tool} style={{ display: "flex", gap: 8, fontSize: 13, lineHeight: 1.7, paddingLeft: 8 }}>
              <span style={{ color: "var(--text-dim)" }}>–</span>
              <span style={{ color: "var(--cyan)" }}>{tool}</span>
              <span style={{ color: "var(--text-muted)", marginLeft: "auto" }}>{count} call{count !== 1 ? "s" : ""}</span>
            </div>
          ))}
        </Section>
      )}

      <Section title="Token Usage">
        <SummaryRow label="Input"     value={(summary.totals?.input_tokens ?? 0).toLocaleString()} />
        <SummaryRow label="Output"    value={(summary.totals?.output_tokens ?? 0).toLocaleString()} />
        <SummaryRow label="Cached"    value={(summary.totals?.cached_tokens ?? 0).toLocaleString()} />
        {(summary.totals?.reasoning_tokens ?? 0) > 0 && (
          <SummaryRow label="Reasoning" value={(summary.totals!.reasoning_tokens!).toLocaleString()} />
        )}
        <SummaryRow label="Total"     value={(summary.totals?.total_tokens ?? 0).toLocaleString()} color="var(--accent)" />
        <SummaryRow label="Requests"  value={summary.totals?.requests ?? 0} />
      </Section>

      {summary.cost_analysis && <CostAnalysisSection costs={summary.cost_analysis} agents={summary.agents} />}
    </div>
  );
}

function CostAnalysisSection({ costs, agents }: { costs: CostAnalysis; agents: ExecutionSummary["agents"] }) {
  const modelByName = Object.fromEntries(agents.map(a => [a.name, a.model]));
  return (
    <Section title="Cost Analysis">
      {Object.entries(costs.agents).map(([name, cost]) => (
        <div key={name} style={{ display: "flex", gap: 8, fontSize: 13, lineHeight: 1.7, paddingLeft: 8 }}>
          <span style={{ color: "var(--text-dim)" }}>–</span>
          <span style={{ color: "var(--violet)" }}>{name}</span>
          {modelByName[name] && <span style={{ color: "var(--text-dim)" }}>({modelByName[name]})</span>}
          <span style={{ color: "var(--text-muted)", marginLeft: "auto" }}>${cost.toFixed(4)}</span>
        </div>
      ))}
      <SummaryRow label="Tool cost"  value={`$${costs.total_tool_cost.toFixed(4)}`} />
      <SummaryRow label="Total cost" value={`$${costs.total_cost.toFixed(4)}`} color="var(--accent)" />
    </Section>
  );
}

// ── Feed ──────────────────────────────────────────────────────────────────

interface Props {
  events: LiveEvent[];
  connected: boolean;
}

export function LiveEventFeed({ events, connected }: Props) {
  // Build stage_index → agent_start timestamp for elapsed-time computation
  const stageStartAt: Record<number, number> = {};
  for (const e of events) {
    if (e.type === "agent_start" && e.stage_index !== undefined) {
      stageStartAt[e.stage_index] = new Date(e.timestamp).getTime();
    }
  }

  const visible = events
    .map((e, i) => ({ e, i, human: humanise(e) }))
    .filter(({ human, e }) => {
      if (human === null) return false;
      // Drop hook-generated agent events that lack stage_index (server.py emits the canonical ones with it)
      if ((e.type === "agent_start" || e.type === "agent_end") && e.stage_index === undefined) return false;
      return true;
    });

  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", gap: 16, marginBottom: 8, fontSize: 13 }}>
        <span aria-label={connected ? "Status: Live" : "Status: Disconnected"}>
          <span
            className={`wf-status-dot wf-status-dot--${connected ? "live" : "dead"}`}
            aria-hidden="true"
          />
          <span style={{ color: connected ? "var(--emerald)" : "var(--rose)" }}>
            {connected ? "Live" : "Disconnected"}
          </span>
        </span>
        <span style={{ color: "var(--text-dim)" }} aria-live="polite" aria-atomic="true">
          {visible.length} steps logged
        </span>
      </div>

      <div
        style={{
          background: "var(--bg-card)",
          border: "1px solid var(--border)",
          borderRadius: 6,
          padding: "8px 0",
          maxHeight: 500,
          overflowY: "auto",
        }}
        role="log"
        aria-live="polite"
        aria-label="Live activity feed"
      >
        {visible.length === 0 && (
          <div style={{ color: "var(--text-dim)", padding: "8px 16px", fontSize: 14 }}>
            Waiting for activity…
          </div>
        )}
        {visible.map(({ e, i, human }) => {
          const elapsedSec: number | null =
            e.type === "agent_end" && e.stage_index !== undefined && stageStartAt[e.stage_index] !== undefined
              ? (new Date(e.timestamp).getTime() - stageStartAt[e.stage_index]) / 1000
              : null;

          return (
          <div key={i}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "6px 16px",
                borderBottom: "1px solid var(--border)",
              }}
            >
              <span style={{ color: "var(--text-dim)", fontSize: 12, minWidth: 64, flexShrink: 0, fontFamily: "var(--mono)" }}>
                {(e as { timestamp?: string }).timestamp?.slice(11, 19) ?? ""}
              </span>
              {e.platform && (
                <span style={{
                  fontSize: 11,
                  padding: "1px 6px",
                  borderRadius: 3,
                  border: "1px solid var(--border-strong)",
                  color: "var(--text-muted)",
                  flexShrink: 0,
                  textTransform: "capitalize",
                }}>
                  {e.platform}
                </span>
              )}
              <span style={{ display: "flex", flexDirection: "column", gap: 1, flex: 1 }}>
                <span style={{ color: human!.color, fontSize: 14 }}>{human!.text}</span>
                {human!.subtext && (
                  <span style={{ color: "var(--text-dim)", fontSize: 11, fontFamily: "var(--mono)" }}>{human!.subtext}</span>
                )}
              </span>
              {elapsedSec !== null && (
                <span style={{ color: "var(--text-dim)", fontSize: 12, fontFamily: "var(--mono)", flexShrink: 0 }}>
                  · {elapsedSec.toFixed(1)}s
                </span>
              )}
              {e.type === "agent_end" && (e.input_tokens !== undefined || e.output_tokens !== undefined) && (
                <span style={{ color: "var(--text-dim)", fontSize: 12, fontFamily: "var(--mono)", flexShrink: 0 }}>
                  · {((e.input_tokens ?? 0) + (e.output_tokens ?? 0)).toLocaleString()} tok
                </span>
              )}
            </div>

            {/* Execution summary block — rendered directly after run_complete row */}
            {e.type === "run_complete" && e.execution_summary && (
              <ExecutionSummaryPanel
                summary={e.execution_summary}
                timestamp={e.timestamp}
              />
            )}
          </div>
          );
        })}
      </div>
    </div>
  );
}
