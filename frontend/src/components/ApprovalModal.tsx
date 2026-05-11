import { useState, useEffect, useRef } from "react";
import { api } from "../api/client";
import type { ApprovalPayload } from "../api/types";

interface Props {
  payload: ApprovalPayload;
  onDecision: (decision: "approve" | "reject") => void;
}

const ACTION_ICONS: Record<string, string> = {
  rotate_api_key: "🔑",
  freeze_budget: "🔒",
  post_slack_alert: "💬",
  send_email_notification: "📧",
  notify_key_owner: "👤",
};

function humaniseAction(action: string): string {
  return action
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

const SEVERITY_LABELS: Record<string, { label: string; color: string; cls: string }> = {
  P0: { label: "Critical", color: "var(--rose)",     cls: "badge--p0" },
  P1: { label: "High",     color: "var(--amber)",    cls: "badge--p1" },
  P2: { label: "Medium",   color: "var(--violet)",   cls: "badge--p2" },
  P3: { label: "Low",      color: "var(--text-dim)", cls: "badge--p3" },
};

export function ApprovalModal({ payload, onDecision }: Props) {
  const [loading, setLoading] = useState<"approve" | "reject" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const rejectRef = useRef<HTMLButtonElement>(null);

  const severityMeta = SEVERITY_LABELS[payload.severity] ?? SEVERITY_LABELS.P0;

  useEffect(() => {
    rejectRef.current?.focus();
  }, []);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") onDecision("reject");
    };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [onDecision]);

  const handleDecision = async (decision: "approve" | "reject") => {
    setLoading(decision);
    setError(null);
    try {
      await api.post("/pipeline/approve", {
        session_id: payload.session_id,
        decision,
      });
      onDecision(decision);
    } catch (e) {
      setError(`Failed to submit decision: ${String(e)}`);
      setLoading(null);
    }
  };

  return (
    <div style={styles.overlay} aria-hidden="true">
      <div
        style={styles.modal}
        role="dialog"
        aria-modal="true"
        aria-labelledby="approval-modal-title"
        aria-describedby="approval-modal-desc"
      >

        {/* ── Header ─────────────────────────────────────────────────── */}
        <div style={styles.header}>
          <div style={styles.headerLeft}>
            <span style={styles.warningIcon} aria-hidden="true">⚠</span>
            <span id="approval-modal-title" style={styles.title}>Approval Required</span>
          </div>
          <span
            className={`badge ${severityMeta.cls}`}
            style={styles.severityBadge}
            aria-label={`Severity: ${severityMeta.label}`}
          >
            {severityMeta.label}
          </span>
        </div>

        {/* ── Meta row ───────────────────────────────────────────────── */}
        <div style={styles.metaRow}>
          <MetaChip label="Platform" value={payload.platform.charAt(0).toUpperCase() + payload.platform.slice(1)} />
        </div>

        <div style={styles.divider} aria-hidden="true" />

        {/* ── Escalated actions ──────────────────────────────────────── */}
        <div style={styles.section}>
          <div style={styles.sectionLabel}>Pending Your Approval</div>
          <div className="wf-note wf-note--error" style={{ marginBottom: 0 }}>
            The AI system has flagged the following actions as needing your review.
            Nothing will run until you confirm.
          </div>
          <ul style={{ ...styles.actionList, listStyle: "none", padding: 0 }} aria-label="Actions requiring approval">
            {payload.escalated_actions.map((action) => (
              <li key={action} style={styles.actionItem}>
                <span style={styles.actionIcon} aria-hidden="true">{ACTION_ICONS[action] ?? "⚙"}</span>
                <span style={styles.actionName}>{humaniseAction(action)}</span>
                <span style={styles.actionTag}>needs approval</span>
              </li>
            ))}
          </ul>
        </div>

        {/* ── Auto-approved actions ──────────────────────────────────── */}
        {payload.approved_actions.length > 0 && (
          <div style={styles.section}>
            <div style={styles.sectionLabel}>Already Handled Automatically</div>
            <ul style={{ ...styles.actionList, opacity: 0.6, listStyle: "none", padding: 0 }} aria-label="Auto-approved actions">
              {payload.approved_actions.map((action) => (
                <li key={action} style={styles.actionItem}>
                  <span style={styles.actionIcon} aria-hidden="true">{ACTION_ICONS[action] ?? "⚙"}</span>
                  <span style={styles.actionName}>{humaniseAction(action)}</span>
                  <span style={{ ...styles.actionTag, color: "var(--emerald)", borderColor: "rgba(16,185,129,0.4)" }}>
                    done automatically
                  </span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* ── Summary ────────────────────────────────────────────────── */}
        <div style={styles.section}>
          <div style={styles.sectionLabel}>What Happened</div>
          <div id="approval-modal-desc" style={styles.summary}>{payload.summary}</div>
        </div>

        {error && (
          <div className="wf-note wf-note--error" style={{ marginTop: 12 }} role="alert">{error}</div>
        )}

        {/* ── Decision buttons ───────────────────────────────────────── */}
        <div style={styles.footer}>
          <button
            ref={rejectRef}
            style={{ ...styles.btn, ...styles.btnReject }}
            onClick={() => handleDecision("reject")}
            disabled={loading !== null}
            aria-label="Decline approval request"
            aria-busy={loading === "reject"}
          >
            {loading === "reject" ? "Declining…" : "Decline"}
          </button>
          <button
            style={{ ...styles.btn, ...styles.btnApprove }}
            onClick={() => handleDecision("approve")}
            disabled={loading !== null}
            aria-label="Approve request and execute actions"
            aria-busy={loading === "approve"}
          >
            {loading === "approve" ? "Approving…" : "Approve & Run"}
          </button>
        </div>

      </div>
    </div>
  );
}

function MetaChip({ label, value }: { label: string; value: string }) {
  return (
    <span style={chipStyles.chip}>
      <span style={chipStyles.label}>{label}</span>
      <span style={chipStyles.value}>{value}</span>
    </span>
  );
}

const chipStyles = {
  chip: {
    display: "inline-flex",
    alignItems: "center",
    gap: 6,
    background: "var(--bg-surface)",
    border: "1px solid var(--border-strong)",
    borderRadius: 4,
    padding: "3px 10px",
    fontSize: 13,
  } as React.CSSProperties,
  label: {
    color: "var(--text-dim)",
  } as React.CSSProperties,
  value: {
    color: "var(--text)",
    fontWeight: 600,
  } as React.CSSProperties,
};

const styles = {
  overlay: {
    position: "fixed" as const,
    inset: 0,
    background: "rgba(0,0,0,0.75)",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    zIndex: 1000,
    backdropFilter: "blur(4px)",
  },
  modal: {
    background: "var(--bg-card)",
    border: "1px solid var(--rose)",
    borderRadius: 8,
    width: "min(640px, calc(100vw - 48px))",
    boxShadow: "0 0 40px rgba(244,63,94,0.2)",
    overflow: "hidden",
  },
  header: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "16px 20px",
    borderBottom: "1px solid var(--border)",
    background: "rgba(244,63,94,0.06)",
  },
  headerLeft: {
    display: "flex",
    alignItems: "center",
    gap: 10,
  },
  warningIcon: {
    fontSize: 18,
    color: "var(--rose)",
  },
  title: {
    fontSize: 16,
    fontWeight: 700,
    color: "var(--rose)",
  },
  severityBadge: {
    fontSize: 12,
    padding: "4px 10px",
  },
  metaRow: {
    display: "flex",
    gap: 8,
    flexWrap: "wrap" as const,
    padding: "12px 20px",
    borderBottom: "1px solid var(--border)",
  },
  divider: {
    height: 1,
    background: "var(--border)",
  },
  section: {
    padding: "14px 20px",
    borderBottom: "1px solid var(--border)",
  },
  sectionLabel: {
    fontSize: 12,
    fontWeight: 600,
    color: "var(--text-muted)",
    marginBottom: 10,
  } as React.CSSProperties,
  actionList: {
    display: "flex",
    flexDirection: "column" as const,
    gap: 6,
    marginTop: 10,
  },
  actionItem: {
    display: "flex",
    alignItems: "center",
    gap: 10,
    padding: "10px 14px",
    background: "var(--bg-surface)",
    border: "1px solid var(--border-strong)",
    borderRadius: 5,
  },
  actionIcon: {
    fontSize: 16,
    width: 22,
    textAlign: "center" as const,
  },
  actionName: {
    flex: 1,
    fontSize: 14,
    fontWeight: 600,
    color: "var(--text)",
  },
  actionTag: {
    fontSize: 11,
    padding: "2px 8px",
    border: "1px solid rgba(244,63,94,0.4)",
    borderRadius: 3,
    color: "var(--rose)",
  } as React.CSSProperties,
  summary: {
    fontSize: 14,
    color: "var(--text-muted)",
    lineHeight: 1.6,
    background: "var(--bg-surface)",
    padding: "12px 16px",
    borderRadius: 5,
    border: "1px solid var(--border)",
  },
  footer: {
    display: "flex",
    justifyContent: "flex-end",
    gap: 10,
    padding: "16px 20px",
  },
  btn: {
    fontSize: 14,
    fontWeight: 600,
    padding: "9px 22px",
    borderRadius: 5,
    cursor: "pointer",
    border: "1px solid",
    transition: "all 0.15s",
  },
  btnReject: {
    background: "transparent",
    color: "var(--text-muted)",
    borderColor: "var(--border-strong)",
  },
  btnApprove: {
    background: "rgba(16,185,129,0.1)",
    color: "var(--emerald)",
    borderColor: "rgba(16,185,129,0.5)",
  },
} as const;
