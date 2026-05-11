import { useSSE } from "../hooks/useSSE";
import { useStatus } from "../hooks/useStatus";
import { useAudit } from "../hooks/useAudit";
import { useAgents } from "../hooks/useAgents";
import { WfLabel } from "../components/WfLabel";
import { LiveEventFeed } from "../components/LiveEventFeed";
import { PipelineStatus } from "../components/PipelineStatus";
import { EventStorePanel } from "../components/EventStorePanel";
import { AuditLog } from "../components/AuditLog";
import { AgentGrid } from "../components/AgentGrid";

export default function Monitor() {
  const { events, connected } = useSSE();
  const { status } = useStatus();
  const { audit } = useAudit();
  const { agents } = useAgents();

  return (
    <div className="wf-page">

      <div className="wf-section">
        <WfLabel color="accent" text="Pipeline Status" />
        <PipelineStatus events={events} />
      </div>

      <div className="wf-section">
        <WfLabel color="cyan" text="Live Activity" />
        <LiveEventFeed events={events} connected={connected} />
      </div>

      <div className="wf-grid-2 wf-section">
        <div>
          <WfLabel color="violet" text="Run History" />
          <EventStorePanel status={status} />
        </div>
        <div>
          <WfLabel color="amber" text="Audit Trail" />
          <AuditLog audit={audit} />
        </div>
      </div>

      <div className="wf-section">
        <WfLabel color="rose" text="HR Agents" />
        <AgentGrid agents={agents} />
      </div>

    </div>
  );
}
