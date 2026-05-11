import { useState } from "react";
import { useSSE } from "../hooks/useSSE";
import { WfLabel } from "../components/WfLabel";
import { ScenariosPanel } from "../components/ScenariosPanel";
import { LiveEventFeed } from "../components/LiveEventFeed";
import { ApprovalModal } from "../components/ApprovalModal";
import type { ApprovalPayload } from "../api/types";
import { useEffect, useRef } from "react";

export default function Scenarios() {
  const { events, connected, clearEvents } = useSSE();
  const [pendingApproval, setPendingApproval] = useState<ApprovalPayload | null>(null);
  const shownApprovals = useRef(new Set<string>());

  useEffect(() => {
    const latest = events.at(-1);
    if (latest?.type === "approval_required") {
      const payload = latest as unknown as ApprovalPayload;
      if (!shownApprovals.current.has(payload.session_id)) {
        shownApprovals.current.add(payload.session_id);
        setPendingApproval(payload);
      }
    }
  }, [events]);

  return (
    <div className="wf-page">

      {pendingApproval && (
        <ApprovalModal
          payload={pendingApproval}
          onDecision={() => setPendingApproval(null)}
        />
      )}

      <div className="wf-section">
        <WfLabel color="accent" text="HR Scenarios" />
        <div className="wf-note wf-note--info" style={{ marginBottom: 16 }}>
          Run an HR onboarding scenario to see how the agent pipeline classifies emails, updates Workday,
          submits background checks, provisions IT access, and registers orientation in real time.
        </div>
        <ScenariosPanel />
      </div>

      <div className="wf-section">
        <WfLabel color="cyan" text="Activity" />
        <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: 6 }}>
          <button className="wf-btn" onClick={clearEvents} style={{ fontSize: 10 }}>clear</button>
        </div>
        <LiveEventFeed events={events} connected={connected} />
      </div>

    </div>
  );
}
