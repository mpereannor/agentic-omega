import { useEffect, useState } from "react";
import type { LiveEvent, ManualStep, ManualStepTool } from "../api/types";
import { api } from "../api/client";
import { useManualRun } from "../hooks/useManualRun";

// ── System color config ───────────────────────────────────────────────────────

const SYSTEM_COLOR: Record<string, string> = {
  Outlook:    "var(--accent)",
  Workday:    "var(--violet)",
  Mintz:      "var(--amber)",
  Excel:      "var(--emerald)",
  ServiceNow: "var(--rose)",
};

const SYSTEM_BG: Record<string, string> = {
  Outlook:    "rgba(0,180,197,0.12)",
  Workday:    "rgba(157,115,248,0.12)",
  Mintz:      "rgba(245,158,11,0.12)",
  Excel:      "rgba(16,185,129,0.12)",
  ServiceNow: "rgba(244,63,94,0.12)",
};

// ── Tool badge ────────────────────────────────────────────────────────────────

function ToolBadge({ tool, compact }: { tool: ManualStepTool; compact?: boolean }) {
  const color = SYSTEM_COLOR[tool.system] ?? "var(--text-muted)";
  const bg    = SYSTEM_BG[tool.system]    ?? "transparent";
  const fired = !!tool.firedAt;
  const done  = !!tool.completedAt;

  let durationMs: number | null = null;
  if (fired && done) {
    durationMs = new Date(tool.completedAt!).getTime() - new Date(tool.firedAt!).getTime();
  }

  const pulseStyle: React.CSSProperties = fired && !done ? {
    animation: "manual-pulse 1s ease-in-out infinite",
  } : {};

  return (
    <div style={{
      display: "inline-flex",
      alignItems: "center",
      gap: 6,
      padding: compact ? "3px 8px" : "5px 10px",
      borderRadius: 4,
      border: `1px solid ${color}`,
      background: done || fired ? bg : "transparent",
      opacity: done || fired ? 1 : 0.45,
      fontSize: compact ? 12 : 13,
      fontFamily: "var(--mono)",
      color,
      transition: "opacity 0.3s, background 0.3s",
      ...pulseStyle,
    }}>
      <span style={{ fontWeight: 600 }}>{tool.system}</span>
      {!compact && (
        <span style={{ color: "var(--text-dim)", fontSize: 11, marginLeft: 2 }}>
          {tool.toolName.replace(/_tool$/, "").replace(/_agent$/, "").replace(/_/g, " ")}
        </span>
      )}
      {done && durationMs !== null && (
        <span style={{
          marginLeft: 4,
          fontSize: 11,
          color: "var(--text-dim)",
          background: "var(--bg-surface)",
          border: "1px solid var(--border)",
          borderRadius: 3,
          padding: "0 4px",
        }}>
          {durationMs < 1000 ? `${durationMs}ms` : `${(durationMs / 1000).toFixed(1)}s`}
        </span>
      )}
      {fired && !done && (
        <span style={{ fontSize: 10, color, marginLeft: 2 }}>firing…</span>
      )}
      {!fired && (
        <span style={{ fontSize: 10, color: "var(--text-dim)", marginLeft: 2 }}>pending</span>
      )}
      {tool.excelFile && (
        <a
          href={`${api.base}/files/excel/${encodeURIComponent(tool.excelFile)}`}
          target="_blank"
          rel="noopener noreferrer"
          onClick={(e) => e.stopPropagation()}
          style={{
            marginLeft: 6,
            fontSize: 10,
            fontFamily: "var(--mono)",
            color: done ? "var(--emerald)" : "var(--text-dim)",
            textDecoration: "none",
            display: "inline-flex",
            alignItems: "center",
            gap: 3,
            opacity: fired ? 1 : 0.5,
            borderBottom: `1px dotted ${done ? "var(--emerald)" : "var(--border-strong)"}`,
            paddingBottom: 1,
          }}
          title={`Open ${tool.excelFile}`}
        >
          <svg width="9" height="9" viewBox="0 0 10 10" fill="none" style={{ flexShrink: 0 }}>
            <rect x="1" y="1" width="6" height="8" rx="1" stroke="currentColor" strokeWidth="1.2"/>
            <path d="M3 4h4M3 6h2" stroke="currentColor" strokeWidth="1"/>
          </svg>
          {tool.excelFile}
        </a>
      )}
    </div>
  );
}

// ── Step status icon ──────────────────────────────────────────────────────────

function StepIcon({ status }: { status: ManualStep["status"] }) {
  if (status === "revealed") {
    return (
      <div style={{
        width: 22, height: 22, borderRadius: "50%",
        background: "rgba(16,185,129,0.15)",
        border: "1.5px solid var(--emerald)",
        display: "flex", alignItems: "center", justifyContent: "center",
        flexShrink: 0,
      }}>
        <svg width="11" height="11" viewBox="0 0 11 11" fill="none">
          <path d="M2 5.5L4.5 8L9 3" stroke="var(--emerald)" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
      </div>
    );
  }
  if (status === "awaiting-continue") {
    return (
      <div style={{
        width: 22, height: 22, borderRadius: "50%",
        background: "rgba(245,158,11,0.15)",
        border: "1.5px solid var(--amber)",
        display: "flex", alignItems: "center", justifyContent: "center",
        flexShrink: 0,
      }}>
        <span style={{ fontSize: 10, color: "var(--amber)", fontWeight: 700 }}>▶</span>
      </div>
    );
  }
  if (status === "active") {
    return (
      <div style={{
        width: 22, height: 22, borderRadius: "50%",
        background: "rgba(0,180,197,0.15)",
        border: "1.5px solid var(--accent)",
        display: "flex", alignItems: "center", justifyContent: "center",
        flexShrink: 0,
        animation: "manual-pulse 1.2s ease-in-out infinite",
      }}>
        <div style={{ width: 7, height: 7, borderRadius: "50%", background: "var(--accent)" }} />
      </div>
    );
  }
  // pending
  return (
    <div style={{
      width: 22, height: 22, borderRadius: "50%",
      border: "1.5px solid var(--border-strong)",
      flexShrink: 0,
    }} />
  );
}

// ── Left step list item ───────────────────────────────────────────────────────

function StepListItem({
  step, index, isActive, onClick,
}: {
  step: ManualStep;
  index: number;
  isActive: boolean;
  onClick: () => void;
}) {
  const uniqueSystems = [...new Set(step.tools.map((t) => t.system))];

  return (
    <button
      onClick={onClick}
      style={{
        display: "flex",
        alignItems: "flex-start",
        gap: 10,
        width: "100%",
        textAlign: "left",
        background: isActive ? "var(--bg-surface)" : "transparent",
        border: "none",
        borderLeft: isActive ? "2px solid var(--accent)" : "2px solid transparent",
        padding: "10px 12px",
        cursor: "pointer",
        transition: "background 0.15s",
      }}
    >
      <StepIcon status={step.status} />
      <div style={{ flex: 1, minWidth: 0 }}>
        <div style={{
          fontSize: 13,
          fontWeight: isActive ? 600 : 400,
          color: step.status === "revealed"
            ? "var(--text-dim)"
            : isActive ? "var(--text)" : "var(--text-muted)",
          marginBottom: 3,
          lineHeight: 1.3,
        }}>
          <span style={{ color: "var(--text-dim)", fontSize: 11, marginRight: 5 }}>
            {String(index + 1).padStart(2, "0")}
          </span>
          {step.label}
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
          {uniqueSystems.map((sys) => (
            <span key={sys} style={{
              fontSize: 10,
              fontFamily: "var(--mono)",
              padding: "1px 5px",
              borderRadius: 3,
              border: `1px solid ${SYSTEM_COLOR[sys] ?? "var(--border)"}`,
              color: SYSTEM_COLOR[sys] ?? "var(--text-dim)",
              opacity: step.status === "pending" ? 0.45 : 1,
            }}>
              {sys}
            </span>
          ))}
        </div>
      </div>
    </button>
  );
}

// ── Active step detail (right panel) ─────────────────────────────────────────

function StepDetail({
  step, stepNumber, canContinue, onContinue, isLast,
}: {
  step: ManualStep;
  stepNumber: number;
  canContinue: boolean;
  onContinue: () => void;
  isLast: boolean;
}) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20, height: "100%", overflowY: "auto", padding: "24px 28px" }}>
      {/* Step header */}
      <div>
        <div style={{ fontSize: 12, fontFamily: "var(--mono)", color: "var(--text-dim)", marginBottom: 6, letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Step {stepNumber}
        </div>
        <div style={{ fontSize: 22, fontWeight: 700, color: "var(--text)", marginBottom: 8 }}>
          {step.label}
        </div>
        <div style={{ fontSize: 14, color: "var(--text-muted)", lineHeight: 1.6 }}>
          {step.description}
        </div>
      </div>

      {/* Tool section */}
      <div>
        <div style={{ fontSize: 12, fontFamily: "var(--mono)", color: "var(--text-dim)", marginBottom: 10, letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Tools
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {step.tools.map((tool) => (
            <ToolBadge key={tool.toolName} tool={tool} />
          ))}
        </div>
      </div>

      {/* Status summary */}
      {step.status === "active" && (
        <div className="wf-note wf-note--info" style={{ fontSize: 13, display: "flex", alignItems: "center", gap: 8 }}>
          <span style={{ animation: "manual-pulse 1s ease-in-out infinite", display: "inline-block", width: 8, height: 8, borderRadius: "50%", background: "var(--accent)", flexShrink: 0 }} />
          Agent is running tools…
        </div>
      )}

      {step.status === "awaiting-continue" && (
        <div className="wf-note wf-note--ok" style={{ fontSize: 13 }}>
          All tools completed for this step.
        </div>
      )}

      {step.status === "revealed" && (
        <div className="wf-note wf-note--ok" style={{ fontSize: 13 }}>
          Step complete.
        </div>
      )}

      {/* Spacer */}
      <div style={{ flex: 1 }} />

      {/* Continue button */}
      {(step.status === "awaiting-continue" || step.status === "active") && (
        <button
          className="wf-btn wf-btn--run"
          onClick={onContinue}
          disabled={!canContinue}
          style={{ padding: "10px 24px", fontSize: 15, fontWeight: 600, alignSelf: "flex-start" }}
        >
          {isLast ? "Finish" : "Continue →"}
        </button>
      )}
    </div>
  );
}

// ── Completion panel ──────────────────────────────────────────────────────────

function CompletionPanel({ onClose }: { onClose: () => void }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", gap: 20, padding: 40, textAlign: "center" }}>
      <div style={{ width: 56, height: 56, borderRadius: "50%", background: "rgba(16,185,129,0.15)", border: "2px solid var(--emerald)", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
          <path d="M5 13L9 17L19 7" stroke="var(--emerald)" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        </svg>
      </div>
      <div>
        <div style={{ fontSize: 20, fontWeight: 700, color: "var(--emerald)", marginBottom: 8 }}>All steps complete</div>
        <div style={{ fontSize: 14, color: "var(--text-muted)" }}>The agent flow ran successfully. Check the activity feed for full results.</div>
      </div>
      <button className="wf-btn wf-btn--run" onClick={onClose} style={{ padding: "8px 24px", fontSize: 14 }}>
        Close
      </button>
    </div>
  );
}

// ── Main panel ────────────────────────────────────────────────────────────────

interface ManualRunPanelProps {
  scenarioId: string;
  scenarioLabel: string;
  toolEvents: LiveEvent[];
  isRunning: boolean;
  onClose: () => void;
}

export function ManualRunPanel({ scenarioId, scenarioLabel, toolEvents, isRunning, onClose }: ManualRunPanelProps) {
  const { state, handleContinue, canContinue, allRevealed } = useManualRun({
    scenarioId,
    toolEvents,
    isRunning,
  });

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  }, [onClose]);

  const { steps, currentStepIndex } = state;
  const [viewIndex, setViewIndex] = useState(currentStepIndex);

  // Track the viewed step — auto-advance to the current active step
  useEffect(() => {
    setViewIndex(currentStepIndex);
  }, [currentStepIndex]);

  const activeStep = steps[viewIndex];
  const totalSteps = steps.length;
  const revealedCount = steps.filter((s) => s.status === "revealed").length;
  const progressPct = totalSteps > 0 ? Math.round((revealedCount / totalSteps) * 100) : 0;

  return (
    <>
      {/* Keyframe injection */}
      <style>{`
        @keyframes manual-pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.4; }
        }
      `}</style>

      {/* Backdrop */}
      <div
        onClick={onClose}
        style={{
          position: "fixed", inset: 0,
          background: "rgba(0,0,0,0.55)",
          zIndex: 999,
        }}
      />

      {/* Drawer */}
      <div style={{
        position: "fixed",
        top: 0, right: 0, bottom: 0,
        width: "min(900px, 100vw)",
        background: "var(--bg)",
        border: "1px solid var(--border-strong)",
        borderRight: "none",
        zIndex: 1000,
        display: "flex",
        flexDirection: "column",
        boxShadow: "-8px 0 40px rgba(0,0,0,0.5)",
      }}>

        {/* Header */}
        <div style={{
          padding: "16px 20px",
          borderBottom: "1px solid var(--border)",
          display: "flex",
          alignItems: "center",
          gap: 12,
          flexShrink: 0,
        }}>
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: 11, fontFamily: "var(--mono)", color: "var(--text-dim)", textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 2 }}>
              Process — Manual
            </div>
            <div style={{ fontSize: 16, fontWeight: 600, color: "var(--text)" }}>
              {scenarioLabel}
            </div>
          </div>

          {/* Running indicator */}
          {isRunning && (
            <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 12, color: "var(--accent)", fontFamily: "var(--mono)" }}>
              <span style={{ width: 7, height: 7, borderRadius: "50%", background: "var(--accent)", display: "inline-block", animation: "manual-pulse 1s ease-in-out infinite" }} />
              Running
            </div>
          )}

          {/* Step counter */}
          <div style={{ fontSize: 12, fontFamily: "var(--mono)", color: "var(--text-dim)" }}>
            {revealedCount}/{totalSteps} steps
          </div>

          {/* Close */}
          <button
            className="wf-btn"
            onClick={onClose}
            style={{ padding: "4px 10px", fontSize: 13 }}
          >
            ✕
          </button>
        </div>

        {/* Progress bar */}
        <div style={{ height: 2, background: "var(--border)", flexShrink: 0 }}>
          <div style={{
            height: "100%",
            width: `${progressPct}%`,
            background: "var(--accent)",
            transition: "width 0.4s ease",
          }} />
        </div>

        {/* Body */}
        <div style={{ flex: 1, display: "flex", overflow: "hidden" }}>
          {/* Left — step list */}
          <div style={{
            width: 240,
            flexShrink: 0,
            borderRight: "1px solid var(--border)",
            overflowY: "auto",
            paddingTop: 8,
            paddingBottom: 8,
          }}>
            {steps.map((step, i) => (
              <StepListItem
                key={step.id}
                step={step}
                index={i}
                isActive={i === viewIndex}
                onClick={() => setViewIndex(i)}
              />
            ))}
          </div>

          {/* Right — detail */}
          <div style={{ flex: 1, overflow: "hidden" }}>
            {allRevealed ? (
              <CompletionPanel onClose={onClose} />
            ) : activeStep ? (
              <StepDetail
                step={activeStep}
                stepNumber={viewIndex + 1}
                canContinue={canContinue && activeStep.status === "awaiting-continue"}
                onContinue={handleContinue}
                isLast={viewIndex === totalSteps - 1}
              />
            ) : (
              <div style={{ padding: 28, color: "var(--text-dim)", fontSize: 14 }}>
                Waiting for the agent to start…
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}

