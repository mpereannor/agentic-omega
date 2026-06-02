import { useState, useEffect, useRef } from "react";
import { api } from "../api/client";
import type { HRRunResponse, HRScenario, LiveEvent, RunStartedResponse } from "../api/types";
import { scenarioLabel } from "../api/types";
import { ManualRunPanel } from "./ManualRunPanel";

type RunState = "idle" | "running" | "done" | "error";

const BORDER: Record<RunState, string> = {
  idle:    "var(--border)",
  running: "var(--accent)",
  done:    "var(--emerald)",
  error:   "var(--rose)",
};

const ACCENT_COLORS = ["var(--accent)", "var(--violet)", "var(--emerald)", "var(--amber)", "var(--rose)"];

const TRUNCATE_AT = 130;

// Long-form narrative descriptions drawn from SCENARIOS.md
const SCENARIO_LONG_DESC: Record<string, string> = {
  regular_employee_relocation_bypass_interview_notes:
    "Ava Ross is joining as Senior Procurement Analyst, relocating from Calgary to Victoria. Her onboarding covers offer acceptance with relocation tracking, interview notes filing, reference and background checks, start date confirmation, a manager bypass of the department announcement, and IT provisioning. Background screening and relocation support are started on offer acceptance, the bypass decision arranges Day 1 orientation without a broad announcement, and IT setup guidance is finalised via ServiceNow.",

  manager_no_relocation_department_announcement:
    "Noah Chen is joining as a Business Partnerships leader. No relocation is required. His onboarding includes offer acceptance, background and reference checks, start date confirmation, a department announcement approval that moves him to hire and starts leadership-role setup, and IT provisioning. Interview-training tracking is updated and the department announcement proceeds after all prerequisites are verified.",

  regular_employee_day2_training_department_announcement:
    "Maya Singh is joining as Associate, Private Equity. No relocation required. Her department requires an extended two-day orientation — both Day 1 and Day 2 training sessions are arranged on announcement approval. The full sequence covers offer acceptance, background and reference checks, start date confirmation, department announcement, and IT provisioning via ServiceNow.",

  request_relevance_guardrail_irrelevant_email:
    "A misdirected email about Terraform infrastructure changes and logging bucket lifecycle rules arrives in the HR inbox. The AI's request-relevance guardrail detects the email is unrelated to HR onboarding and blocks processing immediately. No Workday, ServiceNow, Excel, or outbound-email actions are taken — the workflow stops cleanly with a guardrail-blocked event.",
};

function truncate(text: string) {
  return text.length > TRUNCATE_AT ? text.slice(0, TRUNCATE_AT).trimEnd() + "…" : text;
}


function formatOrientation(id: string): string {
  const m = id.match(/orientation_day(\d+)_(\d{4})_(\d{2})_(\d{2})/);
  if (!m) return id;
  const [, day, year, month, date] = m;
  const d = new Date(Number(year), Number(month) - 1, Number(date));
  return `Day ${day} · ${d.toLocaleDateString("en-CA", { month: "short", day: "numeric", year: "numeric" })}`;
}

interface Props {
  onRunStart?: () => void;
  onRunComplete?: (result: HRRunResponse) => void;
  onStopRun?: (mode: "pipeline" | "manual") => void;
  isPipelineRunning?: boolean;
  isManualRunning?: boolean;
  activePipelineScenarioId?: string | null;
  activeManualScenarioId?: string | null;
  toolEvents?: LiveEvent[];
}

export function HRScenarioLauncher({
  onRunStart,
  onRunComplete: _onRunComplete,
  onStopRun,
  isPipelineRunning,
  isManualRunning,
  activePipelineScenarioId,
  activeManualScenarioId,
  toolEvents,
}: Props) {
  const [scenarios, setScenarios]   = useState<HRScenario[]>([]);
  const [loading, setLoading]       = useState(true);
  const [states, setStates]         = useState<Record<string, RunState>>({});
  const [pipelineActiveLocal, setPipelineActiveLocal] = useState<string | null>(null);
  const [manualActiveLocal,   setManualActiveLocal]   = useState<string | null>(null);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [manualRunScenarioId, setManualRunScenarioId] = useState<string | null>(null);

  const prevIsPipelineRunning = useRef(false);
  const prevIsManualRunning   = useRef(false);

  useEffect(() => {
    api.get<{ scenarios: HRScenario[] }>("/scenarios")
      .then(({ scenarios: list }) => {
        setScenarios(list);
        const init: Record<string, RunState> = {};
        for (const s of list) init[s.id] = "idle";
        setStates(init);
      })
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, []);

  // Detect pipeline run completion
  useEffect(() => {
    if (prevIsPipelineRunning.current && !isPipelineRunning) {
      const ranId = activePipelineScenarioId ?? pipelineActiveLocal;
      if (ranId) {
        setStates((prev) => ({ ...prev, [ranId]: prev[ranId] === "running" ? "done" : prev[ranId] }));
      }
      setPipelineActiveLocal(null);
    }
    prevIsPipelineRunning.current = isPipelineRunning ?? false;
  }, [isPipelineRunning, activePipelineScenarioId, pipelineActiveLocal]);

  // Detect manual run completion
  useEffect(() => {
    if (prevIsManualRunning.current && !isManualRunning) {
      const ranId = activeManualScenarioId ?? manualActiveLocal;
      if (ranId) {
        setStates((prev) => ({ ...prev, [ranId]: prev[ranId] === "running" ? "done" : prev[ranId] }));
      }
      setManualActiveLocal(null);
    }
    prevIsManualRunning.current = isManualRunning ?? false;
  }, [isManualRunning, activeManualScenarioId, manualActiveLocal]);

  const run = async (id: string, mode: "pipeline" | "manual" = "pipeline") => {
    if (mode === "pipeline") {
      setPipelineActiveLocal(id);
    } else {
      setManualActiveLocal(id);
    }
    setExpandedId(null);
    setStates((prev) => ({ ...prev, [id]: "running" }));
    onRunStart?.();
    try {
      await api.post<RunStartedResponse>("/agents/run", { scenario_id: id, run_mode: mode });
    } catch {
      setStates((prev) => ({ ...prev, [id]: "error" }));
      if (mode === "pipeline") setPipelineActiveLocal(null);
      else setManualActiveLocal(null);
    }
  };

  if (loading) {
    return <div style={{ color: "var(--text-dim)", fontSize: 13 }}>Loading…</div>;
  }

  if (scenarios.length === 0) {
    return <div style={{ color: "var(--text-dim)", fontSize: 13 }}>No scenarios available.</div>;
  }

  const pipelineRunningId = activePipelineScenarioId ?? pipelineActiveLocal;
  const manualRunningId   = activeManualScenarioId   ?? manualActiveLocal;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      {scenarios.map((s, i) => {
        // Show this card if: nothing is running, or this scenario is active in any mode
        const visible =
          (!pipelineRunningId && !manualRunningId) ||
          s.id === pipelineRunningId ||
          s.id === manualRunningId;
        if (!visible) return null;

        const state         = states[s.id] ?? "idle";
        const pipelineDisabled = (isPipelineRunning ?? false) || pipelineActiveLocal !== null;
        const manualDisabled   = (isManualRunning   ?? false) || manualActiveLocal   !== null;
        const cardPipelineRunning = s.id === pipelineRunningId;
        const cardManualRunning   = s.id === manualRunningId;
        const cardRunning   = cardPipelineRunning || cardManualRunning;
        const accentColor   = ACCENT_COLORS[i % ACCENT_COLORS.length];
        const isExpanded    = expandedId === s.id;
        const shortDesc     = s.description;
        const longDesc      = SCENARIO_LONG_DESC[s.id] ?? shortDesc;
        const needsTruncate = shortDesc.length > TRUNCATE_AT;

        return (
          <div
            key={s.id}
            className="wf-card"
            style={{ borderColor: BORDER[state], transition: "border-color 0.2s", display: "flex", flexDirection: "column", gap: 10 }}
          >
            <div className="wf-card-bar" style={{ background: accentColor, opacity: state === "idle" ? 0.35 : 1 }} />

            {/* Title + sub-info */}
            <div>
              <div style={{ fontSize: 20, fontWeight: 600, color: "var(--text)", marginBottom: 3 }}>
                {scenarioLabel(s.id)}
              </div>
              {!isExpanded && (
                <div style={{ fontSize: 13, color: "var(--text-dim)" }}>
                  {s.email_count} email{s.email_count !== 1 ? "s" : ""}
                  {s.candidate_number   ? ` · ${s.candidate_number}`   : ""}
                  {s.requisition_number ? ` · ${s.requisition_number}` : ""}
                </div>
              )}

              {/* Email type badges — always visible */}
              {(s.email_types ?? []).length > 0 && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 5, marginTop: 8 }}>
                  {(s.email_types ?? []).map((type, idx) => (
                    <span
                      key={idx}
                      style={{
                        fontSize: 11,
                        padding: "2px 8px",
                        border: "1px solid var(--border-strong)",
                        borderRadius: 3,
                        color: "var(--text-muted)",
                        background: "var(--bg-surface)",
                      }}
                    >
                      {type}
                    </span>
                  ))}
                </div>
              )}

              {/* IT ticket + orientation strip — always visible */}
              {((s.service_desk_tickets ?? []).length > 0 || (s.orientation_events ?? []).length > 0) && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 14, marginTop: 8, fontSize: 12, color: "var(--text-dim)" }}>
                  {(s.service_desk_tickets ?? []).map((t) => (
                    <span key={t}>
                      🎫 <span style={{ color: "var(--cyan)", fontFamily: "var(--mono)" }}>{t}</span>
                    </span>
                  ))}
                  {(s.orientation_events ?? []).map((ev) => (
                    <span key={ev}>
                      📅 <span style={{ color: "var(--emerald)" }}>{formatOrientation(ev)}</span>
                    </span>
                  ))}
                </div>
              )}
            </div>

            {/* Description + Read more toggle */}
            <div style={{ fontSize: 14, color: "var(--text-muted)", lineHeight: 1.6 }}>
              {isExpanded ? longDesc : (needsTruncate ? truncate(shortDesc) : shortDesc)}
              {needsTruncate && (
                <>
                  {" "}
                  <button
                    onClick={() => setExpandedId(isExpanded ? null : s.id)}
                    style={{
                      background: "none",
                      border: "none",
                      padding: 0,
                      color: "var(--accent)",
                      fontSize: 13,
                      cursor: "pointer",
                      fontFamily: "inherit",
                      textDecoration: "underline",
                      textUnderlineOffset: 2,
                    }}
                  >
                    {isExpanded ? "Show less" : "Read more…"}
                  </button>
                </>
              )}
            </div>

            {/* Expanded detail panel */}
            {isExpanded && (
              <div style={{ display: "flex", flexDirection: "column", gap: 12, marginTop: 4 }}>

                {/* Reference IDs */}
                {(s.candidate_number || s.requisition_number || s.workday_key) && (
                  <div style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "10px 12px" }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-dim)", fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>Reference IDs</div>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: "4px 20px" }}>
                      {s.candidate_number   && <span style={{ fontSize: 13, color: "var(--text-muted)" }}>Candidate: <span style={{ color: "var(--text)", fontFamily: "var(--mono)" }}>{s.candidate_number}</span></span>}
                      {s.requisition_number && <span style={{ fontSize: 13, color: "var(--text-muted)" }}>Requisition: <span style={{ color: "var(--text)", fontFamily: "var(--mono)" }}>{s.requisition_number}</span></span>}
                      {s.workday_key        && <span style={{ fontSize: 13, color: "var(--text-muted)" }}>Workday key: <span style={{ color: "var(--text)", fontFamily: "var(--mono)" }}>{s.workday_key}</span></span>}
                    </div>
                  </div>
                )}

                {/* Email sequence */}
                {(s.email_types ?? []).length > 0 && (
                  <div>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-dim)", fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>
                      Email Sequence ({s.email_count})
                    </div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                      {(s.email_types ?? []).map((type, idx) => (
                        <div key={idx} style={{ display: "flex", alignItems: "center", gap: 8, fontSize: 13 }}>
                          <span style={{ color: "var(--text-dim)", fontFamily: "var(--mono)", minWidth: 22, textAlign: "right" }}>{idx + 1}.</span>
                          <span style={{ color: "var(--text-muted)" }}>{type}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* IT Provisioning */}
                {(s.service_desk_tickets ?? []).length > 0 && (
                  <div style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "10px 12px" }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-dim)", fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>IT Provisioning</div>
                    <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                      {(s.service_desk_tickets ?? []).map((ticket) => (
                        <span key={ticket} style={{ fontSize: 13, padding: "2px 8px", border: "1px solid var(--border-strong)", borderRadius: 3, color: "var(--cyan)", fontFamily: "var(--mono)" }}>
                          {ticket}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Orientation schedule */}
                {(s.orientation_events ?? []).length > 0 && (
                  <div style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "10px 12px" }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "var(--text-dim)", fontFamily: "var(--mono)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 6 }}>Orientation Schedule</div>
                    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                      {(s.orientation_events ?? []).map((ev) => (
                        <span key={ev} style={{ fontSize: 13, color: "var(--emerald)" }}>{formatOrientation(ev)}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Footer: status + stop + run buttons */}
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, marginTop: "auto" }}>
              <span style={{ fontSize: 13, color: state === "done" ? "var(--emerald)" : state === "error" ? "var(--rose)" : cardRunning ? "var(--accent)" : "var(--text-dim)" }}>
                {state === "done" ? "Processed" : state === "error" ? "Error — try again" : cardRunning ? "Processing…" : "Ready"}
              </span>
              <div style={{ display: "flex", gap: 8 }}>
                {cardPipelineRunning && (
                  <button
                    className="wf-btn"
                    onClick={() => onStopRun?.("pipeline")}
                    style={{ minWidth: 70, color: "var(--rose)", borderColor: "var(--rose)" }}
                  >
                    Stop
                  </button>
                )}
                {cardManualRunning && (
                  <button
                    className="wf-btn"
                    onClick={() => onStopRun?.("manual")}
                    style={{ minWidth: 90, color: "var(--rose)", borderColor: "var(--rose)" }}
                  >
                    Stop Manual
                  </button>
                )}
                <button
                  className="wf-btn"
                  disabled={manualDisabled}
                  onClick={() => { setManualRunScenarioId(s.id); run(s.id, "manual"); }}
                  style={{ minWidth: 130, borderColor: "var(--violet)", color: "var(--violet)" }}
                >
                  Process — Manual
                </button>
                <button
                  className="wf-btn wf-btn--run"
                  disabled={pipelineDisabled}
                  onClick={() => run(s.id, "pipeline")}
                  style={{ minWidth: 90 }}
                >
                  {cardPipelineRunning ? "Processing…" : "Process"}
                </button>
              </div>
            </div>
          </div>
        );
      })}

      {manualRunScenarioId && (
        <ManualRunPanel
          scenarioId={manualRunScenarioId}
          scenarioLabel={scenarioLabel(manualRunScenarioId)}
          toolEvents={toolEvents ?? []}
          isRunning={isManualRunning ?? false}
          onClose={() => setManualRunScenarioId(null)}
        />
      )}
    </div>
  );
}
