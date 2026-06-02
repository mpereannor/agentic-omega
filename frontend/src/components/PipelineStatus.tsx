import type { LiveEvent } from "../api/types";

type EmailState = "pending" | "active" | "done";

interface RunState {
  emailCount: number;
  emailStates: Record<number, EmailState>;
  doneCount: number;
  running: boolean;
  complete: boolean;
  error: boolean;
  scenario: string | null;
}

function buildRunState(events: LiveEvent[]): RunState {
  // Events arrive newest-first; process chronologically.
  const chronological = [...events].reverse();

  const state: RunState = {
    emailCount: 0,
    emailStates: {},
    doneCount: 0,
    running: false,
    complete: false,
    error: false,
    scenario: null,
  };

  for (const e of chronological) {
    const ev = e as unknown as Record<string, unknown>;
    if (e.type === "run_start") {
      state.emailCount = (ev.email_count as number) ?? 0;
      state.scenario = (ev.scenario as string) ?? null;
      state.running = true;
      state.complete = false;
      state.error = false;
      state.emailStates = {};
      state.doneCount = 0;
    } else if (e.type === "agent_start" && e.stage_index !== undefined) {
      state.emailStates[e.stage_index] = "active";
    } else if (e.type === "agent_end" && e.stage_index !== undefined) {
      state.emailStates[e.stage_index] = "done";
    } else if (e.type === "run_complete") {
      state.running = false;
      state.complete = true;
      for (let i = 0; i < state.emailCount; i++) {
        if (state.emailStates[i] !== "done") state.emailStates[i] = "done";
      }
    } else if (e.type === "run_error") {
      state.running = false;
      state.error = true;
    }
  }

  state.doneCount = Object.values(state.emailStates).filter((s) => s === "done").length;
  return state;
}

const DOT_SIZE = 36;

function EmailDot({ index, state }: { index: number; state: EmailState }) {
  const label = `Email ${index + 1}`;

  const bg =
    state === "done"   ? "var(--emerald)"   :
    state === "active" ? "var(--accent)"    :
                          "var(--bg-surface)";

  const border =
    state === "done"   ? "var(--emerald)"   :
    state === "active" ? "var(--accent)"    :
                          "var(--border-strong)";

  const textColor =
    state === "done" || state === "active" ? "var(--bg)" : "var(--text-dim)";

  return (
    <div
      title={label}
      aria-label={`${label}: ${state}`}
      className={state === "active" ? "wf-node--active" : undefined}
      style={{
        width: DOT_SIZE,
        height: DOT_SIZE,
        borderRadius: "50%",
        border: `2px solid ${border}`,
        background: bg,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: 12,
        fontFamily: "var(--mono)",
        fontWeight: 700,
        color: textColor,
        flexShrink: 0,
        transition: "background 0.25s, border-color 0.25s",
        boxShadow: state === "active" ? `0 0 10px var(--accent)` : "none",
      }}
    >
      {state === "done" ? "✓" : index + 1}
    </div>
  );
}

function Connector({ done }: { done: boolean }) {
  return (
    <div
      aria-hidden="true"
      style={{
        flex: 1,
        height: 2,
        minWidth: 8,
        background: done ? "var(--emerald)" : "var(--border-strong)",
        transition: "background 0.25s",
        alignSelf: "center",
      }}
    />
  );
}

interface Props {
  events: LiveEvent[];
}

export function PipelineStatus({ events }: Props) {
  const run = buildRunState(events);

  const statusText =
    run.error       ? "Run failed"                                       :
    run.complete    ? `All ${run.emailCount} emails processed`            :
    run.running     ? `Processing email ${run.doneCount + 1} of ${run.emailCount}…` :
                      "Ready — run a scenario to begin";

  const statusColor =
    run.error    ? "var(--rose)"    :
    run.complete ? "var(--emerald)" :
    run.running  ? "var(--accent)"  :
                   "var(--text-dim)";

  const pct = run.emailCount > 0
    ? Math.round((run.doneCount / run.emailCount) * 100)
    : 0;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      {/* Status line */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
        <span style={{ fontSize: 13, color: statusColor }}>{statusText}</span>
        {run.emailCount > 0 && (
          <span style={{ fontSize: 11, color: "var(--text-dim)", fontFamily: "var(--mono)" }}>
            {run.doneCount}/{run.emailCount}
          </span>
        )}
      </div>

      {/* Progress bar */}
      {run.emailCount > 0 && (
        <div
          aria-label={`Progress: ${pct}%`}
          style={{
            height: 4,
            borderRadius: 2,
            background: "var(--border-strong)",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              height: "100%",
              width: `${pct}%`,
              background: run.error ? "var(--rose)" : run.complete ? "var(--emerald)" : "var(--accent)",
              transition: "width 0.3s",
              borderRadius: 2,
            }}
          />
        </div>
      )}

      {/* Email dots */}
      {run.emailCount > 0 ? (
        <div
          role="list"
          aria-label="Email processing stages"
          style={{
            display: "flex",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 0,
            rowGap: 8,
          }}
        >
          {Array.from({ length: run.emailCount }, (_, i) => (
            <div key={i} role="listitem" style={{ display: "flex", alignItems: "center" }}>
              <EmailDot index={i} state={run.emailStates[i] ?? "pending"} />
              {i < run.emailCount - 1 && <Connector done={(run.emailStates[i] ?? "pending") === "done"} />}
            </div>
          ))}
        </div>
      ) : (
        <div
          style={{
            fontSize: 11,
            color: "var(--text-dim)",
            background: "var(--bg-surface)",
            border: "1px solid var(--border)",
            borderRadius: 5,
            padding: "10px 14px",
            fontFamily: "var(--mono)",
          }}
        >
          No active run · Pipeline idle
        </div>
      )}
    </div>
  );
}
