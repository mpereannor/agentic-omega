import type { StatusSnapshot } from "../api/types";

interface Props {
  status: StatusSnapshot | null;
}

const PLATFORM_COLORS = ["var(--violet)", "var(--emerald)"];

export function EventStorePanel({ status }: Props) {
  if (!status) return <div style={{ color: "var(--text-dim)", fontSize: 11 }}>Loading…</div>;

  const platformEntries = Object.entries(status.events_by_platform);

  return (
    <div>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${1 + platformEntries.length}, 1fr)`, gap: 8, marginBottom: 12 }}>
        <div
          className="wf-card"
          aria-label={`Total events stored: ${status.total_events}`}
        >
          <div className="wf-card-bar" style={{ background: "var(--accent)" }} aria-hidden="true" />
          <div className="wf-card-num" aria-hidden="true">total</div>
          <div className="wf-card-value" style={{ color: "var(--accent)" }}>
            {status.total_events}
          </div>
          <div className="wf-card-desc">events stored</div>
        </div>
        {platformEntries.map(([platform, count], i) => (
          <div
            key={platform}
            className="wf-card"
            aria-label={`${platform} events: ${count}`}
          >
            <div className="wf-card-bar" style={{ background: PLATFORM_COLORS[i % PLATFORM_COLORS.length] }} aria-hidden="true" />
            <div className="wf-card-num" aria-hidden="true">{platform}</div>
            <div className="wf-card-value" style={{ color: PLATFORM_COLORS[i % PLATFORM_COLORS.length] }}>
              {count}
            </div>
            <div className="wf-card-desc">events</div>
          </div>
        ))}
      </div>
      <ul className="wf-list" role="list" aria-label="Recent events" style={{ listStyle: "none", padding: 0, margin: 0 }}>
        {status.recent.slice(0, 5).map((e) => (
          <li key={e.event_id} className="wf-list-item" role="listitem">
            <span className="wf-list-num" style={{ color: "var(--text-dim)" }}>{e.timestamp.slice(11, 19)}</span>
            <span style={{ color: "var(--accent)", flex: 1, fontSize: 11 }}>{e.event_type}</span>
            <span style={{ color: "var(--text-dim)", fontSize: 10 }}>[{e.platform}]</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
