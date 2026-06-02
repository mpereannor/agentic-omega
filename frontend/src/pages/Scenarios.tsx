import { useSSE } from "../hooks/useSSE";
import { useAudit } from "../hooks/useAudit";
import { ScenariosPanel } from "../components/ScenariosPanel";
import { PipelineStatus } from "../components/PipelineStatus";
import { LiveEventFeed } from "../components/LiveEventFeed";
import { WfLabel } from "../components/WfLabel";
import { scenarioLabel } from "../api/types";

const STATUS_COLOR: Record<string, string> = {
  completed: "var(--emerald)",
  escalated: "var(--amber)",
  error:     "var(--rose)",
  blocked:   "var(--rose)",
};

const C = {
  muted: "var(--text-muted)",
  dim:   "var(--text-dim)",
} as const;

export default function Scenarios() {
  const { events, connected } = useSSE();
  const { audit } = useAudit();

  const records = audit?.records ?? [];

  const scenarioCounts: Record<string, number> = {};
  for (const r of records) {
    const scenarioId = (r.data as Record<string, unknown>)?.scenario_id as string | undefined;
    if (scenarioId) scenarioCounts[scenarioId] = (scenarioCounts[scenarioId] ?? 0) + 1;
  }

  return (
    <div className="wf-page">
      <div
        className="wf-section"
        style={{
          display: "grid",
          gridTemplateColumns: "minmax(0, 2fr) minmax(0, 1fr)",
          gap: 24,
          alignItems: "start",
        }}
      >
        <div>
          <WfLabel color="accent" text="Scenarios" />
          <ScenariosPanel />
        </div>
        <div>
          <WfLabel color="cyan" text="Email Pipeline" />
          <PipelineStatus events={events} />
        </div>
      </div>

      <div className="wf-section">
        <WfLabel color="violet" text="Activity" />
        <LiveEventFeed events={events} connected={connected} />
      </div>

      {Object.keys(scenarioCounts).length > 0 && (
        <div className="wf-section">
          <WfLabel color="violet" text="Scenarios Run" />
          <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
            {Object.entries(scenarioCounts)
              .sort(([, a], [, b]) => b - a)
              .map(([id, count]) => (
                <div key={id} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div style={{ flex: 1, fontSize: 11, color: C.muted, fontFamily: "var(--mono)" }}>
                    {id.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())}
                  </div>
                  <div style={{ width: Math.max(count * 20, 4), height: 4, background: "var(--violet)", borderRadius: 2, transition: "width 0.3s" }} />
                  <div style={{ fontSize: 11, color: "var(--violet)", fontFamily: "var(--mono)", minWidth: 24, textAlign: "right" }}>{count}</div>
                </div>
              ))}
          </div>
        </div>
      )}

      <div className="wf-section">
        <WfLabel color="amber" text="Run History" />
        {records.length === 0 ? (
          <div style={{ color: C.dim, fontSize: 12, marginTop: 8 }}>No runs yet. Run a scenario above to get started.</div>
        ) : (
          <div style={{ overflowX: "auto", marginTop: 8 }}>
            <table className="wf-table" aria-label="HR run history">
              <thead>
                <tr>
                  <th scope="col">Time</th>
                  <th scope="col">Scenario</th>
                  <th scope="col">Email Type</th>
                  <th scope="col">Status</th>
                  <th scope="col" style={{ textAlign: "right" }}>Tokens</th>
                </tr>
              </thead>
              <tbody>
                {records.slice(0, 30).map((r) => {
                  const data        = r.data as Record<string, unknown>;
                  const runStatus   = data?.status      as string | undefined;
                  const emailType   = data?.email_type  as string | undefined;
                  const scenarioId  = data?.scenario_id as string | undefined;
                  const tokenUsage  = data?.token_usage as Record<string, number> | undefined;
                  const totalTokens = tokenUsage?.total_tokens;
                  const statusColor = STATUS_COLOR[runStatus ?? ""] ?? C.muted;
                  const friendlyScenario = scenarioId ? scenarioLabel(scenarioId) : "—";
                  return (
                    <tr key={r.event_id}>
                      <td style={{ color: C.dim, fontFamily: "var(--mono)", fontSize: 11 }}>{String(r.timestamp).slice(0, 19).replace("T", " ")}</td>
                      <td style={{ color: C.muted, fontSize: 12 }}>{friendlyScenario}</td>
                      <td style={{ color: "var(--accent)", fontSize: 12 }}>{emailType ?? "—"}</td>
                      <td><span style={{ color: statusColor, fontSize: 12 }}>{runStatus ?? "—"}</span></td>
                      <td style={{ color: "var(--text-dim)", fontFamily: "var(--mono)", fontSize: 11, textAlign: "right" }}>
                        {totalTokens !== undefined ? totalTokens.toLocaleString() : "—"}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
