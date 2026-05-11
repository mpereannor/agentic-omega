import type { LiveEvent } from "../api/types";

const AGENT_LABELS: Record<string, string> = {
  Ingester:  "Collecting usage data",
  Detector:  "Scanning for anomalies",
  Analyst:   "Analyzing alert details",
  Governor:  "Checking governance policies",
  Executor:  "Executing approved actions",
  Reporter:  "Generating activity report",
  Recorder:  "Saving to audit log",
};

function humanise(e: LiveEvent): { text: string; color: string } | null {
  switch (e.type) {
    case "tool_start":
    case "tool_end":
      return null; // hide tool-level events

    case "agent_start": {
      const label = AGENT_LABELS[e.agent_name ?? ""] ?? e.agent_name ?? "Agent";
      return { text: label + "…", color: "var(--emerald)" };
    }
    case "agent_end": {
      const label = AGENT_LABELS[e.agent_name ?? ""] ?? e.agent_name ?? "Agent";
      return { text: label + " — complete", color: "var(--accent)" };
    }
    case "handoff":
      return { text: "Passing to next step…", color: "var(--text-muted)" };

    case "approval_required":
      return { text: "⚠ Action required — waiting for your approval", color: "var(--amber)" };

    case "approval_resolved":
      return { text: "✓ Decision recorded", color: "var(--emerald)" };

    case "connected":
      return { text: "Connected — watching for activity", color: "var(--text-dim)" };

    default: {
      const raw = e.type.replace(/_/g, " ");
      const text = raw.charAt(0).toUpperCase() + raw.slice(1);
      return { text, color: "var(--text-muted)" };
    }
  }
}

interface Props {
  events: LiveEvent[];
  connected: boolean;
}

export function LiveEventFeed({ events, connected }: Props) {
  const visible = events
    .map((e, i) => ({ e, i, human: humanise(e) }))
    .filter(({ human }) => human !== null);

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
          maxHeight: 360,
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
        {visible.map(({ e, i, human }) => (
          <div
            key={i}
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
            <span style={{ color: human!.color, fontSize: 14 }}>{human!.text}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
