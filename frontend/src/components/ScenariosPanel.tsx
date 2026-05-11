import { useState, useCallback, useEffect } from "react";
import { api } from "../api/client";
import type { HRScenario, HRRunResponse, HRManagerOutput } from "../api/types";

type ScenarioState = "idle" | "running" | "completed" | "error";

interface CardState {
  state: ScenarioState;
  sessionId: string | null;
  traceId: string | null;
  log: string[];
  output: HRManagerOutput | null;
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
          initial[s.id] = { state: "idle", sessionId: null, traceId: null, log: [], output: null };
        }
        setCards(initial);
      })
      .catch(() => undefined)
      .finally(() => setLoading(false));
  }, []);

  const patch = useCallback(
    (id: string, update: Partial<CardState> | ((prev: CardState) => Partial<CardState>)) => {
      setCards((prev) => {
        const current = prev[id] ?? { state: "idle", sessionId: null, traceId: null, log: [], output: null };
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
    patch(scenario.id, { state: "running", log: [], sessionId: null, traceId: null, output: null });
    appendLog(scenario.id, `starting ${scenario.id}…`);
    onEvent?.(`▶ ${scenario.id}`);

    try {
      const res = await api.post<HRRunResponse>("/agents/run", { scenario_id: scenario.id });
      patch(scenario.id, {
        state: "completed",
        sessionId: res.session_id ?? null,
        traceId: res.trace_id ?? null,
        output: res.manager_output,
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
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 14 }}>
      {scenarios.map((scenario, i) => {
        const card = cards[scenario.id] ?? { state: "idle" as ScenarioState, sessionId: null, traceId: null, log: [], output: null };
        const isRunning = card.state === "running";
        const borderColor = STATE_BORDER[card.state];
        const accentColor = ACCENT_COLORS[i % ACCENT_COLORS.length];

        return (
          <div
            key={scenario.id}
            className="wf-card"
            style={{ borderColor, transition: "border-color 0.2s", display: "flex", flexDirection: "column", gap: 10 }}
          >
            <div className="wf-card-bar" style={{ background: accentColor, opacity: card.state === "idle" ? 0.3 : 1 }} />

            <div>
              <div className="wf-card-title" style={{ fontSize: 13, marginBottom: 4 }}>
                {scenario.id.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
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
              <div style={{ fontSize: 10, background: "var(--bg-surface)", border: "1px solid var(--border)", borderRadius: 4, padding: "8px 10px" }}>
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

            {card.log.length > 0 && (
              <div className="wf-code" style={{ maxHeight: 72, fontSize: 10, padding: "6px 10px", marginBottom: 0 }}>
                {card.log.map((line, idx) => (
                  <span key={idx} className="wf-code-line">{line}</span>
                ))}
              </div>
            )}

            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, marginTop: "auto" }}>
              <span style={{ fontSize: 11, color: stateColor(card.state) }}>
                {stateLabel(card.state)}
              </span>
              <button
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
