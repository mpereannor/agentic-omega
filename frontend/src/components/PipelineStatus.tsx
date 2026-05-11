import type { LiveEvent } from "../api/types";

const STAGES = ["Manager Agent", "Offer Acceptance Processor", "Orientation Facilitator", "IT Onboarding Agent", "Excel Specialist"];

type State = "idle" | "active" | "done";

const STATE_CLASS: Record<State, string> = {
  idle:   "",
  active: "wf-node--active",
  done:   "wf-node--done",
};

const STATE_LABEL: Record<State, string> = {
  idle:   "idle",
  active: "active",
  done:   "done",
};

interface Props {
  events: LiveEvent[];
}

export function PipelineStatus({ events }: Props) {
  const states: Record<string, State> = Object.fromEntries(STAGES.map((s) => [s, "idle"]));

  for (const e of events) {
    const name = e.agent_name;
    if (!name || !STAGES.includes(name)) continue;
    if (e.type === "agent_start") states[name] = "active";
    if (e.type === "agent_end")   states[name] = "done";
  }

  return (
    <div className="wf-flow" role="list" aria-label="Pipeline stage status">
      {STAGES.map((stage) => (
        <div
          key={stage}
          className={`wf-node ${STATE_CLASS[states[stage]]}`}
          role="listitem"
          aria-label={`${stage}: ${STATE_LABEL[states[stage]]}`}
        >
          <div className="wf-node-label">{stage}</div>
          <div className="wf-node-sub">{STATE_LABEL[states[stage]]}</div>
        </div>
      ))}
    </div>
  );
}
