import { useState } from "react";
import type { EvalResult } from "../api/types";

interface Props {
  result: EvalResult;
}

export function EvalResults({ result }: Props) {
  const [expanded, setExpanded] = useState(true);

  const passBg = result.passed
    ? "rgba(16,185,129,0.08)"
    : "rgba(244,63,94,0.08)";
  const passBorder = result.passed ? "var(--emerald)" : "var(--rose)";
  const passLabel = result.passed ? "PASS" : "FAIL";
  const passColor = result.passed ? "var(--emerald)" : "var(--rose)";

  return (
    <div
      style={{
        border: `1px solid ${passBorder}`,
        borderRadius: 4,
        background: passBg,
        overflow: "hidden",
        fontSize: 11,
        fontFamily: "var(--mono)",
      }}
    >
      {/* header */}
      <button
        onClick={() => setExpanded((v) => !v)}
        style={{
          display: "flex",
          alignItems: "center",
          gap: 8,
          width: "100%",
          padding: "6px 10px",
          background: "none",
          border: "none",
          borderBottom: expanded ? `1px solid ${passBorder}` : "none",
          cursor: "pointer",
          color: "var(--text)",
          fontFamily: "var(--mono)",
          fontSize: 11,
        }}
      >
        <span style={{ color: "var(--text-dim)", textTransform: "uppercase", letterSpacing: "0.08em" }}>
          eval
        </span>
        <span
          style={{
            padding: "1px 6px",
            border: `1px solid ${passColor}`,
            borderRadius: 3,
            color: passColor,
            fontWeight: 700,
            fontSize: 10,
            letterSpacing: "0.06em",
          }}
        >
          {passLabel}
        </span>
        <span style={{ color: "var(--accent)", fontWeight: 600 }}>
          {result.score}/10
        </span>
        <span style={{ flex: 1, textAlign: "right", color: "var(--text-dim)", fontSize: 10 }}>
          {expanded ? "▾ collapse" : "▸ expand"}
        </span>
      </button>

      {/* check list */}
      {expanded && (
        <div style={{ padding: "6px 10px", display: "flex", flexDirection: "column", gap: 3 }}>
          {result.checks.map((check) => (
            <div
              key={check.name}
              style={{ display: "flex", alignItems: "flex-start", gap: 6 }}
            >
              <span
                style={{
                  color: check.passed ? "var(--emerald)" : "var(--rose)",
                  flexShrink: 0,
                  lineHeight: 1.5,
                }}
              >
                {check.passed ? "✓" : "✗"}
              </span>
              <span style={{ color: "var(--text-muted)" }}>
                <span style={{ color: "var(--text)", fontWeight: 600 }}>
                  {check.name.replace("anthropic/", "ant/").replace("openai/", "oai/")}
                </span>
                {" — "}
                {check.message}
              </span>
            </div>
          ))}
          <div
            style={{
              marginTop: 4,
              paddingTop: 4,
              borderTop: "1px solid var(--border)",
              color: "var(--text-dim)",
              fontSize: 10,
            }}
          >
            {result.summary}
          </div>
        </div>
      )}
    </div>
  );
}
