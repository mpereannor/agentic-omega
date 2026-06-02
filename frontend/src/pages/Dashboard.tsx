import { useState, useEffect, useRef, useCallback, useMemo } from "react";
import { useAudit } from "../hooks/useAudit";
import { useStatus } from "../hooks/useStatus";
import { useAgents } from "../hooks/useAgents";
import { useSSE } from "../hooks/useSSE";
import { WfLabel } from "../components/WfLabel";
import { HRScenarioLauncher } from "../components/HRScenarioLauncher";
import { PipelineStatus } from "../components/PipelineStatus";
import { LiveEventFeed } from "../components/LiveEventFeed";
import { ApprovalModal } from "../components/ApprovalModal";
import { api } from "../api/client";
import type { ApprovalPayload, ExecutionSummary, HRRunResponse, LiveEvent } from "../api/types";
import { scenarioLabel } from "../api/types";
import { TOOL_EXCEL_FILE } from "../data/manualRunSteps";

// ── Helpers ────────────────────────────────────────────────────────────────

function useLastRunResult(events: LiveEvent[]) {
  const complete = events.find((e) => e.type === "run_complete");
  if (!complete) return null;
  const ev = complete as unknown as Record<string, unknown>;
  const output = ev.output as Record<string, unknown> | undefined;
  const scenario = ev.scenario as string | undefined;
  return output ? { output, scenario } : null;
}


const STATUS_COLORS: Record<string, string> = {
  completed: "var(--emerald)",
  ignored:   "var(--text-dim)",
  failed:    "var(--rose)",
};

// ── ResultPanel ────────────────────────────────────────────────────────────

function ResultPanel({ output, scenario }: { output: Record<string, unknown>; scenario?: string }) {
  const status     = output.status as string | undefined;
  const emailType  = output.email_type as string | undefined;
  const actions    = (output.actions as string[] | undefined) ?? [];
  const gaps       = (output.gaps as string[] | undefined) ?? [];
  const summary    = output.summary as string | undefined;
  const escalation = output.escalation_summary as string | undefined;
  const statusColor = STATUS_COLORS[status ?? ""] ?? "var(--text-muted)";

  return (
    <div
      style={{
        background: "var(--bg-card)",
        border: "1px solid var(--emerald)",
        borderRadius: 6,
        overflow: "hidden",
        boxShadow: "0 0 16px rgba(16,185,129,0.12)",
      }}
    >
      <div
        style={{
          padding: "10px 14px",
          borderBottom: "1px solid var(--border)",
          background: "rgba(16,185,129,0.06)",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 8,
          flexWrap: "wrap",
        }}
      >
        <span style={{ fontSize: 12, fontWeight: 700, color: "var(--emerald)" }}>Run Complete</span>
        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
          {emailType && (
            <span style={{ fontSize: 11, padding: "2px 8px", border: "1px solid var(--accent)", borderRadius: 3, color: "var(--accent)", fontFamily: "var(--mono)" }}>
              {emailType}
            </span>
          )}
          {status && (
            <span style={{ fontSize: 11, padding: "2px 8px", border: `1px solid ${statusColor}`, borderRadius: 3, color: statusColor, fontFamily: "var(--mono)" }}>
              {status}
            </span>
          )}
          {scenario && (
            <span style={{ fontSize: 10, color: "var(--text-dim)", fontFamily: "var(--mono)", alignSelf: "center" }}>
              {scenarioLabel(scenario)}
            </span>
          )}
        </div>
      </div>

      <div style={{ padding: "12px 14px", display: "flex", flexDirection: "column", gap: 10 }}>
        {summary && (
          <p style={{ fontSize: 13, color: "var(--text-muted)", lineHeight: 1.6, margin: 0 }}>{summary}</p>
        )}
        {actions.length > 0 && (
          <div>
            <div style={{ fontSize: 10, color: "var(--text-dim)", marginBottom: 5, fontFamily: "var(--mono)", letterSpacing: "0.05em" }}>ACTIONS TAKEN</div>
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "flex", flexDirection: "column", gap: 4 }}>
              {actions.map((a, i) => (
                <li key={i} style={{ display: "flex", alignItems: "flex-start", gap: 6, fontSize: 12, color: "var(--text)" }}>
                  <span style={{ color: "var(--emerald)", flexShrink: 0 }}>✓</span>
                  {a}
                </li>
              ))}
            </ul>
          </div>
        )}
        {gaps.length > 0 && status !== "completed" && (
          <div>
            <div style={{ fontSize: 10, color: "var(--text-dim)", marginBottom: 5, fontFamily: "var(--mono)", letterSpacing: "0.05em" }}>GAPS / MISSING INFO</div>
            <ul style={{ listStyle: "none", padding: 0, margin: 0, display: "flex", flexDirection: "column", gap: 4 }}>
              {gaps.map((g, i) => (
                <li key={i} style={{ display: "flex", alignItems: "flex-start", gap: 6, fontSize: 12, color: "var(--amber)" }}>
                  <span style={{ flexShrink: 0 }}>⚠</span>
                  {g}
                </li>
              ))}
            </ul>
          </div>
        )}
        {escalation && (
          <div className="wf-note wf-note--error" style={{ marginBottom: 0, fontSize: 12 }}>
            <strong>Escalation:</strong> {escalation}
          </div>
        )}
      </div>
    </div>
  );
}

// ── Static helpers ─────────────────────────────────────────────────────────

const C = {
  text:    "var(--text)",
  muted:   "var(--text-muted)",
  dim:     "var(--text-dim)",
  surface: "var(--bg-surface)",
  border:  "var(--border)",
} as const;

const EXCEL_AGENT_FILE: Record<string, string> = {
  "Relocation Tracker Excel Agent":        "Relocation_Hire.xlsx",
  "Provisioning Matrix Excel Agent":       "Persona and Device Provisioning Matrix.xlsx",
  "Payroll Start Dates Excel Agent":       "Payroll_BiWeekly_Start Dates 2026.xlsx",
  "Interview Training Excel Agent":        "Waitlist - Interview Training at BCI.xlsx",
};

const EXCEL_TOOL_OP: Record<string, { label: string; write: boolean }> = {
  get_workbook_metadata: { label: "metadata read", write: false },
  read_data_from_excel:  { label: "data read",     write: false },
  insert_rows:           { label: "row inserted",  write: true  },
  write_data_to_excel:   { label: "data written",  write: true  },
};

const WORKDAY_TOOL_OP: Record<string, { label: string; write: boolean }> = {
  read_candidate_details_workday_tool: { label: "candidate read",  write: false },
  update_candidate_profile_tool:       { label: "profile updated", write: true  },
  move_to_hire_workday_tool:           { label: "moved to hire",   write: true  },
  create_workday_org_tool:             { label: "org created",     write: true  },
};

// Reverse map: Excel file → step label (derived from TOOL_EXCEL_FILE)
const FILE_STEP_LABEL: Record<string, string> = {
  [TOOL_EXCEL_FILE.relocation_excel_agent]:          "Submit Background Check",
  [TOOL_EXCEL_FILE.payroll_dates_agent]:             "Notify Hiring Manager",
  [TOOL_EXCEL_FILE.interview_training_excel_agent]:  "Update Interview Training",
  [TOOL_EXCEL_FILE.provisioning_matrix_excel_agent]: "IT Provisioning",
};

function friendlyName(id: string): string {
  return id.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function StatCard({ label, value, color }: { label: string; value: string | number; color: string }) {
  return (
    <div className="wf-card" style={{ flex: 1, minWidth: 140 }}>
      <div className="wf-card-bar" style={{ background: color }} />
      <div className="wf-card-num" style={{ color: C.dim }}>{label}</div>
      <div className="wf-card-value" style={{ color, fontSize: 28, fontWeight: 700, fontFamily: "var(--mono)" }}>
        {value}
      </div>
    </div>
  );
}


// ── Evals ─────────────────────────────────────────────────────────────────

function MetricChip({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
      <span style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.05em" }}>{label}</span>
      <span style={{ fontSize: 14, fontWeight: 700, color, fontFamily: "var(--mono)" }}>{value}</span>
    </div>
  );
}

function EvalCard({ run }: { run: HRRunResponse }) {
  const scenario = run.scenario;
  const status   = run.manager_output.status;
  const es       = run.execution_summary;
  const statusColor = STATUS_COLORS[status ?? ""] ?? "var(--text-muted)";

  if (!es) {
    return (
      <div className="wf-card">
        <div className="wf-card-bar" style={{ background: "var(--amber)" }} />
        <div style={{ padding: "10px 14px", fontSize: 13, color: C.dim }}>
          {scenario ? friendlyName(scenario) : "Unknown scenario"} — no telemetry
        </div>
      </div>
    );
  }

  const { duration_seconds, totals, agents, tool_usage, cost_analysis } = es;
  const cacheHitPct = totals.total_tokens > 0
    ? ((totals.cached_tokens / totals.total_tokens) * 100).toFixed(0)
    : "0";
  const topTools = Object.entries(tool_usage).sort(([, a], [, b]) => b - a).slice(0, 5);

  return (
    <div className="wf-card" style={{ borderColor: "var(--amber)", boxShadow: "0 0 12px rgba(245,158,11,0.08)" }}>
      <div className="wf-card-bar" style={{ background: "var(--amber)" }} />

      <div style={{ padding: "10px 14px", borderBottom: "1px solid var(--border)", background: "rgba(245,158,11,0.04)", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
        <span style={{ fontSize: 13, fontWeight: 700, color: "var(--amber)" }}>
          {scenario ? friendlyName(scenario) : "Run"}
        </span>
        <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
          {status && (
            <span style={{ fontSize: 11, padding: "2px 8px", border: `1px solid ${statusColor}`, borderRadius: 3, color: statusColor, fontFamily: "var(--mono)" }}>{status}</span>
          )}
          {run.session_id && (
            <span style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)" }}>{run.session_id.slice(0, 8)}</span>
          )}
        </div>
      </div>

      <div style={{ padding: "12px 14px", display: "flex", flexDirection: "column", gap: 14 }}>

        <div style={{ display: "flex", gap: 20, flexWrap: "wrap" }}>
          <MetricChip label="duration"      value={`${duration_seconds.toFixed(1)}s`}              color="var(--accent)"  />
          <MetricChip label="total tokens"  value={totals.total_tokens.toLocaleString()}            color="var(--violet)"  />
          <MetricChip label="cache hit"     value={`${cacheHitPct}%`}                              color="var(--cyan)"    />
          {cost_analysis && (
            <MetricChip label="cost"        value={`$${cost_analysis.total_cost.toFixed(4)}`}      color="var(--emerald)" />
          )}
          <MetricChip label="requests"      value={String(totals.requests)}                        color={C.muted}        />
        </div>

        <div>
          <div style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>Token Breakdown</div>
          <div style={{ display: "flex", gap: 20, flexWrap: "wrap" }}>
            {([
              { label: "input",  value: totals.input_tokens,  color: "var(--accent)"  },
              { label: "output", value: totals.output_tokens, color: "var(--emerald)" },
              { label: "cached", value: totals.cached_tokens, color: "var(--cyan)"    },
            ] as const).map(({ label, value, color }) => (
              <div key={label} style={{ display: "flex", flexDirection: "column", gap: 2 }}>
                <span style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)" }}>{label}</span>
                <span style={{ fontSize: 13, fontWeight: 600, color, fontFamily: "var(--mono)" }}>{value.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>

        {agents.length > 0 && (
          <div>
            <div style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>Agents</div>
            <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
              {agents.map((a) => {
                const agentTokens = a.token_usage.input + a.token_usage.output;
                const agentCalls  = Object.values(a.tool_usage).reduce((s, n) => s + n, 0);
                return (
                  <div key={a.name} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 12 }}>
                    <span style={{ flex: 1, color: C.muted, minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{a.name}</span>
                    {a.model && <span style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", flexShrink: 0 }}>{a.model}</span>}
                    <span style={{ color: "var(--violet)", fontFamily: "var(--mono)", flexShrink: 0 }}>{agentTokens.toLocaleString()} tok</span>
                    <span style={{ color: C.dim, fontFamily: "var(--mono)", flexShrink: 0 }}>{agentCalls} calls</span>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {topTools.length > 0 && (
          <div>
            <div style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>Top Tools</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {topTools.map(([tool, count]) => (
                <span key={tool} style={{ fontSize: 11, padding: "2px 8px", border: "1px solid var(--border-strong)", borderRadius: 3, color: C.muted, fontFamily: "var(--mono)" }}>
                  {tool} <span style={{ color: "var(--amber)" }}>×{count}</span>
                </span>
              ))}
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

function EvalsSection({ runs }: { runs: HRRunResponse[] }) {
  return (
    <>
      <WfLabel color="amber" text="Evals" />
      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {runs.map((r, i) => (
          <EvalCard key={i} run={r} />
        ))}
      </div>
    </>
  );
}

// ── WorkdayRecordPanel ─────────────────────────────────────────────────────

function WorkdayRecordPanel({ candidates }: { candidates: Record<string, unknown>[] }) {
  if (candidates.length === 0) return null;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      {candidates.map((c, i) => {
        const lifecycle = c.lifecycle_stage as string | undefined;
        const notes     = (c.candidate_profile_notes as unknown[] | undefined) ?? [];
        const attachments = (c.candidate_profile_attachments as unknown[] | undefined) ?? [];
        const isHired   = lifecycle === "Move to Hire";
        return (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <div style={{ width: 6, height: 6, borderRadius: "50%", flexShrink: 0, background: isHired ? "var(--emerald)" : C.border }} />
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontSize: 11, color: C.muted, fontFamily: "var(--mono)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                {(c.first_name as string) ?? ""} {(c.last_name as string) ?? ""} — {(c.job_title as string) ?? ""}
              </div>
              {lifecycle && (
                <div style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", marginTop: 1 }}>
                  status: {lifecycle}
                </div>
              )}
            </div>
            <div style={{ display: "flex", gap: 6, flexShrink: 0 }}>
              {notes.length > 0 && (
                <span style={{ fontSize: 10, color: "var(--accent)", fontFamily: "var(--mono)" }}>{notes.length} note{notes.length !== 1 ? "s" : ""}</span>
              )}
              {attachments.length > 0 && (
                <span style={{ fontSize: 10, color: "var(--violet)", fontFamily: "var(--mono)" }}>{attachments.length} attach.</span>
              )}
              {isHired && (
                <span style={{ fontSize: 10, color: "var(--emerald)", fontFamily: "var(--mono)" }}>moved to hire</span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

// ── Dashboard ──────────────────────────────────────────────────────────────

export default function Dashboard() {
  const { audit }   = useAudit();
  const { status }  = useStatus();
  const { agents }  = useAgents();
  const {
    events,
    pipelineEvents,
    manualToolEvents,
    connected,
    clearEvents,
    forceStopRunning,
    isPipelineRunning,
    isManualRunning,
    activePipelineScenarioId,
    activeManualScenarioId,
  } = useSSE();

  const [pendingApproval,    setPendingApproval]    = useState<ApprovalPayload | null>(null);
  const [completedRuns,      setCompletedRuns]      = useState<HRRunResponse[]>([]);
  const [workdayCandidates,  setWorkdayCandidates]  = useState<Record<string, unknown>[]>([]);
  const shownApprovals = useRef(new Set<string>());
  const activityRef    = useRef<HTMLDivElement>(null);

  const scrollToActivity = useCallback(() => {
    activityRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, []);

  const handleRunComplete = useCallback((result: HRRunResponse) => {
    setCompletedRuns((prev) => [result, ...prev]);
  }, []);

  const handleStopRun = useCallback(async (mode?: "pipeline" | "manual") => {
    const resolvedMode = mode ?? "pipeline";
    forceStopRunning(resolvedMode);
    try { await api.stopRun(resolvedMode); } catch { /* best-effort */ }
  }, [forceStopRunning]);

  const handleClear = useCallback(() => {
    clearEvents();
    setCompletedRuns([]);
  }, [clearEvents]);

  useEffect(() => {
    const latest = events.at(-1);
    if (latest?.type === "approval_required") {
      const payload = latest as unknown as ApprovalPayload;
      if (!shownApprovals.current.has(payload.session_id)) {
        shownApprovals.current.add(payload.session_id);
        setPendingApproval(payload);
      }
    }
  }, [events]);

  // Build HRRunResponse from run_complete SSE event (deduped by session_id)
  useEffect(() => {
    const completeEvent = events.find((e) => e.type === "run_complete" && e.manager_output);
    if (!completeEvent?.manager_output) return;
    const runResult: HRRunResponse = {
      status: "completed",
      session_id: completeEvent.session_id ?? "",
      scenario: completeEvent.scenario ?? "",
      manager_output: completeEvent.manager_output,
      execution_summary: completeEvent.execution_summary,
    };
    setCompletedRuns((prev) =>
      prev.some((r) => r.session_id === runResult.session_id) ? prev : [runResult, ...prev]
    );
  }, [events]);

  // Refresh Workday candidate state after every run_complete
  useEffect(() => {
    if (!events.some((e) => e.type === "run_complete")) return;
    api.get<{ candidates: Record<string, unknown>[]; count: number }>("/workday/candidates")
      .then((res) => setWorkdayCandidates(res.candidates ?? []))
      .catch(() => undefined);
  }, [events]);

  const lastResult   = useLastRunResult(events);
  const totalRuns    = status?.run_count ?? 0;
  const totalAgents  = agents?.count ?? 0;
  const lastRun      = status?.last_run_at ? new Date(status.last_run_at).toLocaleString() : "—";
  const records      = audit?.records ?? [];

  const excelActivity = useMemo(() => {
    const seen = new Set<string>();
    const result: Array<{ file: string; op: string; write: boolean }> = [];
    for (const e of events) {
      if (e.type !== "tool_start" || !e.tool_name || !e.agent_name) continue;
      const file   = EXCEL_AGENT_FILE[e.agent_name];
      const opInfo = EXCEL_TOOL_OP[e.tool_name];
      if (!file || !opInfo) continue;
      const key = `${file}|${opInfo.label}`;
      if (seen.has(key)) continue;
      seen.add(key);
      result.push({ file, op: opInfo.label, write: opInfo.write });
    }
    return result;
  }, [events]);

  const workdayActivity = useMemo(() => {
    const seen = new Set<string>();
    const result: Array<{ tool: string; op: string; write: boolean }> = [];
    for (const e of events) {
      if (e.type !== "tool_start" || !e.tool_name) continue;
      const opInfo = WORKDAY_TOOL_OP[e.tool_name];
      if (!opInfo) continue;
      if (seen.has(e.tool_name)) continue;
      seen.add(e.tool_name);
      result.push({ tool: e.tool_name, op: opInfo.label, write: opInfo.write });
    }
    return result;
  }, [events]);

  return (
    <div className="wf-page">

      {pendingApproval && (
        <ApprovalModal payload={pendingApproval} onDecision={() => setPendingApproval(null)} />
      )}

      {/* ── Zone 1 + 2: Scenarios ↔ Pipeline ──────────────────────────── */}
      <div
        className="wf-section"
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 1fr) minmax(0, 1fr)",
          gap: 24,
          alignItems: "start",
        }}
      >
        {/* Zone 1 — Scenario cards */}
        <div>
          <WfLabel color="accent" text="Scenarios" />
          <div className="wf-note wf-note--info" style={{ marginBottom: 14 }}>
            Select a scenario below to start AI-assisted onboarding processing.
          </div>
          <HRScenarioLauncher
            onRunStart={scrollToActivity}
            onRunComplete={handleRunComplete}
            onStopRun={handleStopRun}
            isPipelineRunning={isPipelineRunning}
            isManualRunning={isManualRunning}
            activePipelineScenarioId={activePipelineScenarioId}
            activeManualScenarioId={activeManualScenarioId}
            toolEvents={manualToolEvents}
          />
        </div>

        {/* Zone 2 + 3 — Pipeline progress + Result + Email type breakdown */}
        <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
          <div>
            <WfLabel color="cyan" text="Email Pipeline" />
            <PipelineStatus events={pipelineEvents} />
            <div style={{ marginTop: 14 }}>
              <div style={{ fontSize: 11, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 8 }}>Workday Updates</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                {Object.entries(WORKDAY_TOOL_OP).map(([toolName, meta]) => {
                  const activity = workdayActivity.find((a) => a.tool === toolName);
                  return (
                    <div key={toolName} style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      <div style={{ width: 6, height: 6, borderRadius: "50%", flexShrink: 0, background: activity?.write ? "var(--emerald)" : activity ? "var(--accent)" : C.border }} />
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ fontSize: 11, color: C.muted, fontFamily: "var(--mono)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                          {toolName.replace(/_tool$/, "").replace(/_/g, " ")}
                        </div>
                      </div>
                      {activity && (
                        <div style={{ fontSize: 10, color: activity.write ? "var(--emerald)" : "var(--accent)", fontFamily: "var(--mono)", whiteSpace: "nowrap" }}>
                          {activity.op}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
            {workdayCandidates.length > 0 && (
              <div style={{ marginTop: 14 }}>
                <div style={{ fontSize: 11, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 8 }}>Workday Record</div>
                <WorkdayRecordPanel candidates={workdayCandidates} />
              </div>
            )}
            <div style={{ marginTop: 14 }}>
              <div style={{ fontSize: 11, color: C.dim, fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 8 }}>Excel Resources</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 5 }}>
                {Object.entries(EXCEL_AGENT_FILE).map(([, file]) => {
                  const activity = excelActivity.find((a) => a.file === file);
                  return (
                    <div key={file} style={{ display: "flex", alignItems: "center", gap: 8 }}>
                      <div style={{ width: 6, height: 6, borderRadius: "50%", flexShrink: 0, background: activity?.write ? "var(--emerald)" : activity ? "var(--accent)" : C.border }} />
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <a
                          href={`${api.base}/files/excel/${encodeURIComponent(file)}`}
                          target="_blank"
                          rel="noopener noreferrer"
                          style={{ textDecoration: "none" }}
                        >
                          <div style={{ fontSize: 11, color: C.muted, fontFamily: "var(--mono)", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                            {file}
                          </div>
                        </a>
                        {FILE_STEP_LABEL[file] && (
                          <div style={{ fontSize: 10, color: C.dim, fontFamily: "var(--mono)", marginTop: 1 }}>
                            Step: {FILE_STEP_LABEL[file]}
                          </div>
                        )}
                      </div>
                      {activity && (
                        <div style={{ fontSize: 10, color: activity.write ? "var(--emerald)" : "var(--accent)", fontFamily: "var(--mono)", whiteSpace: "nowrap" }}>
                          {activity.op}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
          {lastResult && (
            <div>
              <WfLabel color="emerald" text="Latest Result" />
              <ResultPanel output={lastResult.output} scenario={lastResult.scenario} />
            </div>
          )}
        </div>
      </div>

      {/* ── Zone 4: Live activity ──────────────────────────────────────── */}
      <div ref={activityRef} className="wf-section">
        <WfLabel color="violet" text="Activity" />
        <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: 6 }}>
          <button className="wf-btn" onClick={handleClear} style={{ fontSize: 10 }}>clear</button>
        </div>
        <LiveEventFeed events={events} connected={connected} />
      </div>

      {/* ── Evals ─────────────────────────────────────────────────────── */}
      {completedRuns.length > 0 && (
        <div className="wf-section">
          <EvalsSection runs={completedRuns} />
        </div>
      )}

      {/* ── Historical summary ─────────────────────────────────────────── */}
      <div className="wf-section">
        <WfLabel color="accent" text="Run Summary" />
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginTop: 8 }}>
          <StatCard label="scenarios run"   value={totalRuns}          color="var(--accent)"  />
          <StatCard label="AI agents"       value={totalAgents}        color="var(--violet)"  />
          <StatCard label="cases processed" value={audit?.count ?? 0}  color="var(--emerald)" />
        </div>
        <div style={{ marginTop: 12, fontSize: 11, color: C.dim }}>Last run: {lastRun}</div>
      </div>


    </div>
  );
}
