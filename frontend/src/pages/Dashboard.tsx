import { useAudit } from "../hooks/useAudit";
import { useStatus } from "../hooks/useStatus";
import { useAgents } from "../hooks/useAgents";
import { WfLabel } from "../components/WfLabel";

const C = {
  text:    "var(--text)",
  muted:   "var(--text-muted)",
  dim:     "var(--text-dim)",
  surface: "var(--bg-surface)",
  border:  "var(--border)",
} as const;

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

const STATUS_COLOR: Record<string, string> = {
  completed:  "var(--emerald)",
  escalated:  "var(--amber)",
  error:      "var(--rose)",
  blocked:    "var(--rose)",
};

export default function Dashboard() {
  const { audit } = useAudit();
  const { status } = useStatus();
  const { agents } = useAgents();

  const totalRuns = status?.run_count ?? 0;
  const totalAgents = agents?.count ?? 0;
  const lastRun = status?.last_run_at
    ? new Date(status.last_run_at).toLocaleString()
    : "—";

  const records = audit?.records ?? [];

  const emailTypeCounts: Record<string, number> = {};
  const scenarioCounts: Record<string, number> = {};
  for (const r of records) {
    const emailType = (r.data as Record<string, unknown>)?.email_type as string | undefined;
    const scenarioId = (r.data as Record<string, unknown>)?.scenario_id as string | undefined;
    if (emailType) emailTypeCounts[emailType] = (emailTypeCounts[emailType] ?? 0) + 1;
    if (scenarioId) scenarioCounts[scenarioId] = (scenarioCounts[scenarioId] ?? 0) + 1;
  }

  return (
    <div className="wf-page">

      <div className="wf-section">
        <WfLabel color="accent" text="Run Summary" />
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginTop: 8 }}>
          <StatCard label="total runs" value={totalRuns} color="var(--accent)" />
          <StatCard label="active agents" value={totalAgents} color="var(--violet)" />
          <StatCard label="audit records" value={audit?.count ?? 0} color="var(--emerald)" />
        </div>
        <div style={{ marginTop: 12, fontSize: 11, color: C.dim }}>
          Last run: {lastRun}
        </div>
      </div>

      {Object.keys(scenarioCounts).length > 0 && (
        <div className="wf-section">
          <WfLabel color="violet" text="Scenarios Run" />
          <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
            {Object.entries(scenarioCounts)
              .sort(([, a], [, b]) => b - a)
              .map(([id, count]) => (
                <div key={id} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div style={{ flex: 1, fontSize: 11, color: C.muted, fontFamily: "var(--mono)" }}>{id}</div>
                  <div
                    style={{
                      width: Math.max(count * 20, 4),
                      height: 4,
                      background: "var(--violet)",
                      borderRadius: 2,
                      transition: "width 0.3s",
                    }}
                  />
                  <div style={{ fontSize: 11, color: "var(--violet)", fontFamily: "var(--mono)", minWidth: 24, textAlign: "right" }}>
                    {count}
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      {Object.keys(emailTypeCounts).length > 0 && (
        <div className="wf-section">
          <WfLabel color="emerald" text="Email Types Processed" />
          <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
            {Object.entries(emailTypeCounts)
              .sort(([, a], [, b]) => b - a)
              .map(([type, count]) => (
                <div key={type} style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div style={{ flex: 1, fontSize: 11, color: C.muted }}>{type}</div>
                  <div
                    style={{
                      width: Math.max(count * 20, 4),
                      height: 4,
                      background: "var(--emerald)",
                      borderRadius: 2,
                      transition: "width 0.3s",
                    }}
                  />
                  <div style={{ fontSize: 11, color: "var(--emerald)", fontFamily: "var(--mono)", minWidth: 24, textAlign: "right" }}>
                    {count}
                  </div>
                </div>
              ))}
          </div>
        </div>
      )}

      <div className="wf-section">
        <WfLabel color="amber" text="Run History" />
        {records.length === 0 ? (
          <div style={{ color: C.dim, fontSize: 12, marginTop: 8 }}>
            No runs yet. Head to Scenarios to run a workflow.
          </div>
        ) : (
          <div style={{ overflowX: "auto", marginTop: 8 }}>
            <table className="wf-table" aria-label="HR run history">
              <thead>
                <tr>
                  <th scope="col">Time</th>
                  <th scope="col">Scenario</th>
                  <th scope="col">Email Type</th>
                  <th scope="col">Status</th>
                  <th scope="col">Trace</th>
                </tr>
              </thead>
              <tbody>
                {records.slice(0, 30).map((r) => {
                  const data = r.data as Record<string, unknown>;
                  const runStatus = data?.status as string | undefined;
                  const emailType = data?.email_type as string | undefined;
                  const scenarioId = data?.scenario_id as string | undefined;
                  const traceId = data?.trace_id as string | undefined;
                  const statusColor = STATUS_COLOR[runStatus ?? ""] ?? C.muted;
                  return (
                    <tr key={r.event_id}>
                      <td style={{ color: C.dim, fontFamily: "var(--mono)", fontSize: 11 }}>
                        {String(r.timestamp).slice(0, 19).replace("T", " ")}
                      </td>
                      <td style={{ color: C.muted, fontSize: 11, fontFamily: "var(--mono)" }}>
                        {scenarioId ?? "—"}
                      </td>
                      <td style={{ color: "var(--accent)", fontSize: 11 }}>
                        {emailType ?? "—"}
                      </td>
                      <td>
                        <span style={{ color: statusColor, fontSize: 11, fontFamily: "var(--mono)" }}>
                          {runStatus ?? "—"}
                        </span>
                      </td>
                      <td style={{ color: C.dim, fontSize: 10, fontFamily: "var(--mono)" }}>
                        {traceId ? traceId.slice(0, 12) + "…" : "—"}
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
