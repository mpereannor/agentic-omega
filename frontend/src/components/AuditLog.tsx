import type { AuditResponse } from "../api/types";

interface Props {
  audit: AuditResponse | null;
}

export function AuditLog({ audit }: Props) {
  if (!audit) return <div style={{ color: "var(--text-dim)", fontSize: 11 }}>Loading…</div>;

  const records = [...audit.records].reverse().slice(0, 10);

  return (
    <div style={{ overflowX: "auto" }}>
      <div style={{ color: "var(--text-dim)", fontSize: 10, marginBottom: 8 }} aria-live="polite">
        {audit.count} records · {audit.platform}
      </div>
      {records.length === 0 ? (
        <div style={{ color: "var(--text-dim)", fontSize: 11 }}>No audit records yet.</div>
      ) : (
        <table className="wf-table" aria-label="Recent audit log">
          <thead>
            <tr>
              <th scope="col">Time</th>
              <th scope="col">Platform</th>
              <th scope="col">Event</th>
              <th scope="col">Data</th>
            </tr>
          </thead>
          <tbody>
            {records.map((r) => (
              <tr key={r.event_id}>
                <td style={{ color: "var(--text-dim)", fontFamily: "var(--mono)" }}>
                  {String(r.timestamp).slice(11, 19)}
                </td>
                <td style={{ color: "var(--text-muted)", textTransform: "capitalize" }}>{r.platform}</td>
                <td style={{ color: "var(--accent)" }}>
                  {((r.data as Record<string, unknown>)?.event_type as string | undefined) ?? "—"}
                </td>
                <td style={{ color: "var(--text-dim)", fontSize: 10 }}>
                  {JSON.stringify(r.data).slice(0, 60)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
