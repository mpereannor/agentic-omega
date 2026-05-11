import { useState } from "react";
import { api } from "../api/client";
import type { ApprovalPayload, EvalResult, PipelineRunResponse } from "../api/types";
import { EvalResults } from "./EvalResults";

const PLATFORMS = ["both", "anthropic", "openai"];
const SCENARIOS = ["normal", "outage", "cost_spike", "key_expiry", "license_expiry"];

interface Props {
  onPendingApproval?: (payload: ApprovalPayload) => void;
  onClearLogs?: () => void;
}

export function TriggerPanel({ onPendingApproval, onClearLogs }: Props) {
  const [platform, setPlatform] = useState("both");
  const [scenario, setScenario] = useState("normal");
  const [running, setRunning] = useState(false);
  const [lastResult, setLastResult] = useState<string | null>(null);
  const [evalResult, setEvalResult] = useState<EvalResult | null>(null);

  const handleRun = async () => {
    onClearLogs?.();
    setRunning(true);
    setLastResult(null);
    setEvalResult(null);
    try {
      const res = await api.post<PipelineRunResponse>("/pipeline/run", { platform, scenario });
      if (res.status === "pending_approval") {
        setLastResult(`⏸ ${res.session_id.slice(0, 8)}… — awaiting approval`);
        onPendingApproval?.(res as ApprovalPayload);
      } else {
        setLastResult(`✓ ${res.session_id.slice(0, 8)}… — ${res.status}`);
        if (res.eval) setEvalResult(res.eval);
      }
    } catch (e) {
      setLastResult(`Error: ${String(e)}`);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
        <label htmlFor="trigger-platform" className="sr-only">Platform</label>
        <select
          id="trigger-platform"
          className="wf-select"
          value={platform}
          onChange={(e) => setPlatform(e.target.value)}
        >
          {PLATFORMS.map((p) => <option key={p}>{p}</option>)}
        </select>

        <label htmlFor="trigger-scenario" className="sr-only">Scenario</label>
        <select
          id="trigger-scenario"
          className="wf-select"
          value={scenario}
          onChange={(e) => setScenario(e.target.value)}
        >
          {SCENARIOS.map((s) => <option key={s}>{s}</option>)}
        </select>

        <button
          className="wf-btn wf-btn--run"
          onClick={handleRun}
          disabled={running}
          aria-label="Run pipeline"
          aria-busy={running}
        >
          {running ? "running…" : "▶ run"}
        </button>

        <span
          aria-live="polite"
          aria-atomic="true"
          style={{ color: "var(--text-muted)", fontSize: 11 }}
        >
          {lastResult ?? ""}
        </span>
      </div>

      {evalResult && <EvalResults result={evalResult} />}
    </div>
  );
}
