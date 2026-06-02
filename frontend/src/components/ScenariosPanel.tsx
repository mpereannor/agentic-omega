import { useState, useCallback, useEffect } from "react";
import { api } from "../api/client";
import type { HRScenario, HRRunResponse, HRManagerOutput, ExecutionSummary } from "../api/types";
import { scenarioLabel } from "../api/types";

type ScenarioState = "idle" | "running" | "completed" | "error";

interface CardState {
  state: ScenarioState;
  sessionId: string | null;
  traceId: string | null;
  log: string[];
  output: HRManagerOutput | null;
  executionSummary: ExecutionSummary | null;
  showSummary: boolean;
}

const STATE_BORDER: Record<ScenarioState, string> = {
  idle:      "var(--wire)",
  running:   "var(--accent)",
  completed: "var(--emerald)",
  error:     "var(--rose)",
};

interface Props {
  onEvent?: (msg: string) => void;
}

export function ScenariosPanel({ onEvent }: Props) {
  const [scenarios, setScenarios] = useState<HRScenario[]>([]);
  const [loading, setLoading] = useState(true);
  const [cards, setCards] = useState<Record<string, CardState>>({});

  useEffect(() => {
    api.get<{ scenarios: HRScenario[]; count: number }>("/scenarios")
      .then(({ scenarios: list }) => {
        setScenarios(list);
        const initial: Record<string, CardState> = {};
        for (const s of list) {
          initial[s.id] = { state: "idle", sessionId: null, traceId: null, log: [], output: null, executionSummary: null, showSummary: false };
        }
        setCards(initial);
      })
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, []);

  const patch = useCallback(
    (id: string, update: Partial<CardState> | ((prev: CardState) => Partial<CardState>)) => {
      setCards((prev) => {
        const current = prev[id] ?? { state: "idle", sessionId: null, traceId: null, log: [], output: null, executionSummary: null, showSummary: false };
        const changes = typeof update === "function" ? update(current) : update;
        return { ...prev, [id]: { ...current, ...changes } };
      });
    },
    []
  );

  const appendLog = useCallback(
    (id: string, msg: string) => {
      patch(id, (prev) => ({ log: [...prev.log.slice(-49), msg] }));
    },
    [patch]
  );

  const runScenario = async (scenario: HRScenario) => {
    patch(scenario.id, { state: "running", log: [], sessionId: null, traceId: null, output: null, executionSummary: null, showSummary: false });
    appendLog(scenario.id, `starting ${scenario.id}…`);
    onEvent?.(`▶ ${scenario.id}`);

    try {
      const res = await api.post<HRRunResponse>("/agents/run", { scenario_id: scenario.id });
      patch(scenario.id, {
        state: "completed",
        sessionId: res.session_id ?? null,
        traceId: res.trace_id ?? null,
        output: res.manager_output,
        executionSummary: res.execution_summary ?? null,
      });
      const status = res.manager_output?.status;
      appendLog(scenario.id, `✓ completed — ${status ?? "done"}`);
      onEvent?.(`✓ ${scenario.id} completed`);
    } catch (e) {
      patch(scenario.id, { state: "error" });
      appendLog(scenario.id, `✗ ${String(e)}`);
      onEvent?.(`✗ ${scenario.id} error`);
    }
  };

  if (loading) {
    return <div style={{ color: "var(--text-dim)", fontSize: 12 }}>Loading scenarios…</div>;
  }

  if (scenarios.length === 0) {
    return <div style={{ color: "var(--text-dim)", fontSize: 12 }}>No scenarios found. Check data/scenarios.json.</div>;
  }

  const ACCENT_COLORS = ["var(--accent)", "var(--violet)", "var(--emerald)", "var(--amber)", "var(--rose)"];

  return (
    <div data-testid="scenarios-grid" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 14 }}>
      {scenarios.map((scenario, i) => {
        const card = cards[scenario.id] ?? { state: "idle" as ScenarioState, sessionId: null, traceId: null, log: [], output: null, executionSummary: null, showSummary: false };
        const isRunning = card.state === "running";
        const borderColor = STATE_BORDER[card.state];
        const accentColor = ACCENT_COLORS[i % ACCENT_COLORS.length];

        return (
          <div
            key={scenario.id}
            data-testid={`scenario-card-${scenario.id}`}
            className="wf-card"
            style={{ borderColor, transition: "border-color 0.2s", display: "flex", flexDirection: "column", gap: 10 }}
          >
            <div className="wf-card-bar" style={{ background: accentColor, opacity: card.state === "idle" ? 0.3 : 1 }} />

            <div>
              <div className="wf-card-title" style={{ fontSize: 13, marginBottom: 4 }}>
                {scenarioLabel(scenario.id)}
              </div>
              <div style={{ fontSize: 10, color: "var(--text-dim)", fontFamily: "var(--mono)" }}>
                {scenario.email_count} email{scenario.email_count !== 1 ? "s" : ""}
                {scenario.candidate_number ? ` · ${scenario.candidate_number}` : ""}
              </div>
            </div>

            <div className="wf-card-desc" style={{ fontSize: 11, lineHeight: 1.6, flex: 1 }}>
              {scenario.description}
            </div>

            {card.output && (
              <div data-testid="output-block" style={{ fontSize: 10, background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "8px 10px" }}>
                {card.output.email_type && (
                  <div style={{ marginBottom: 4 }}>
                    <span style={{ color: "var(--text-dim)" }}>email_type: </span>
                    <span style={{ color: "var(--accent)", fontFamily: "var(--mono)" }}>{card.output.email_type}</span>
                  </div>
                )}
                {card.output.status && (
                  <div style={{ marginBottom: 4 }}>
                    <span style={{ color: "var(--text-dim)" }}>status: </span>
                    <span style={{ color: "var(--emerald)", fontFamily: "var(--mono)" }}>{card.output.status}</span>
                  </div>
                )}
                {card.output.actions?.length ? (
                  <div>
                    <span style={{ color: "var(--text-dim)" }}>actions: </span>
                    <span style={{ color: "var(--text-muted)", fontFamily: "var(--mono)" }}>
                      {card.output.actions.slice(0, 3).join(", ")}
                      {card.output.actions.length > 3 ? " …" : ""}
                    </span>
                  </div>
                ) : null}
              </div>
            )}

            {card.executionSummary && (
              <div>
                <button
                  data-testid="summary-toggle"
                  className="wf-btn"
                  style={{ fontSize: 10, width: "100%", textAlign: "left", padding: "4px 8px" }}
                  onClick={() => patch(scenario.id, (prev) => ({ showSummary: !prev.showSummary }))}
                >
                  {card.showSummary ? "▾" : "▸"} execution summary
                </button>

                {card.showSummary && (
                  <div data-testid="summary-detail" style={{ marginTop: 6, display: "flex", flexDirection: "column", gap: 8 }}>
                    {/* Run totals */}
                    <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                      <SummaryChip label="duration" value={`${card.executionSummary.duration_seconds.toFixed(1)}s`} color="var(--accent)" />
                      <SummaryChip label="tokens" value={card.executionSummary.totals.total_tokens.toLocaleString()} color="var(--violet)" />
                      <SummaryChip label="cached" value={card.executionSummary.totals.cached_tokens.toLocaleString()} color="var(--cyan, #22d3ee)" />
                      <SummaryChip label="requests" value={String(card.executionSummary.totals.requests)} color="var(--text-muted)" />
                    </div>

                    {/* Per-agent breakdown */}
                    {card.executionSummary.agents.length > 0 && (
                      <div data-testid="agents-section" style={{ fontSize: 10, background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, overflow: "hidden" }}>
                        <div style={{ padding: "5px 8px", borderBottom: "1px solid var(--border)", color: "var(--text-dim)", fontFamily: "var(--mono)", fontSize: 9, letterSpacing: "0.05em" }}>
                          AGENTS
                        </div>
                        {card.executionSummary.agents.map((agent) => (
                          <div key={agent.name} style={{ padding: "5px 8px", borderBottom: "1px solid var(--border)", display: "flex", flexDirection: "column", gap: 3 }}>
                            <div style={{ fontFamily: "var(--mono)", color: "var(--text)", fontSize: 10, fontWeight: 600 }}>
                              {agent.name}
                            </div>
                            <div style={{ display: "flex", gap: 10, color: "var(--text-dim)", fontFamily: "var(--mono)", fontSize: 9 }}>
                              {agent.duration_seconds != null && (
                                <span>{agent.duration_seconds.toFixed(1)}s</span>
                              )}
                              <span>in {agent.token_usage.input.toLocaleString()} / out {agent.token_usage.output.toLocaleString()}</span>
                            </div>
                            {Object.keys(agent.tool_usage).length > 0 && (
                              <div style={{ display: "flex", gap: 4, flexWrap: "wrap" }}>
                                {Object.entries(agent.tool_usage)
                                  .sort((a, b) => b[1] - a[1])
                                  .map(([tool, count]) => (
                                    <span key={tool} style={{ background: "var(--bg)", border: "1px solid var(--border)", borderRadius: 3, padding: "1px 5px", fontSize: 9, fontFamily: "var(--mono)", color: "var(--text-muted)" }}>
                                      {tool} ×{count}
                                    </span>
                                  ))}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Aggregate tool usage */}
                    {Object.keys(card.executionSummary.tool_usage).length > 0 && (
                      <div style={{ fontSize: 10, background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, overflow: "hidden" }}>
                        <div style={{ padding: "5px 8px", borderBottom: "1px solid var(--border)", color: "var(--text-dim)", fontFamily: "var(--mono)", fontSize: 9, letterSpacing: "0.05em" }}>
                          ALL TOOL CALLS
                        </div>
                        <div style={{ padding: "6px 8px", display: "flex", gap: 4, flexWrap: "wrap" }}>
                          {Object.entries(card.executionSummary.tool_usage)
                            .sort((a, b) => b[1] - a[1])
                            .map(([tool, count]) => (
                              <span key={tool} style={{ background: "var(--bg)", border: "1px solid var(--border)", borderRadius: 3, padding: "2px 6px", fontSize: 9, fontFamily: "var(--mono)", color: "var(--emerald)" }}>
                                {tool} <span style={{ color: "var(--text-dim)" }}>×{count}</span>
                              </span>
                            ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}

            {card.log.length > 0 && (
              <div className="wf-code" style={{ maxHeight: 72, fontSize: 10, padding: "6px 10px", marginBottom: 0 }}>
                {card.log.map((line, idx) => (
                  <span key={idx} className="wf-code-line">{line}</span>
                ))}
              </div>
            )}

            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, marginTop: "auto" }}>
              <span data-testid="state-label" style={{ fontSize: 11, color: stateColor(card.state) }}>
                {stateLabel(card.state)}
              </span>
              <button
                data-testid="run-btn"
                className="wf-btn wf-btn--run"
                disabled={isRunning}
                onClick={() => runScenario(scenario)}
              >
                {isRunning ? "running…" : "▶ run"}
              </button>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function SummaryChip({ label, value, color }: { label: string; value: string; color: string }) {
  return (
    <div style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "3px 8px", fontSize: 9, fontFamily: "var(--mono)", display: "flex", flexDirection: "column", alignItems: "center", gap: 1 }}>
      <span style={{ color: "var(--text-dim)", fontSize: 8, letterSpacing: "0.05em" }}>{label.toUpperCase()}</span>
      <span style={{ color, fontWeight: 600 }}>{value}</span>
    </div>
  );
}

function stateLabel(s: ScenarioState): string {
  switch (s) {
    case "idle":      return "ready";
    case "running":   return "running…";
    case "completed": return "✓ completed";
    case "error":     return "✗ error";
  }
}

function stateColor(s: ScenarioState): string {
  switch (s) {
    case "idle":      return "var(--text-dim)";
    case "running":   return "var(--accent)";
    case "completed": return "var(--emerald)";
    case "error":     return "var(--rose)";
  }
}
