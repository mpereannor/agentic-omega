import type { AgentsResponse } from "../api/types";

interface Props {
  agents: AgentsResponse | null;
}

const AGENT_DESCRIPTIONS: Record<string, string> = {
  "Manager Agent":                  "Classifies inbound HR emails and orchestrates the full onboarding workflow",
  "Offer Acceptance Processor":     "Submits background checks via Mintz and tracks relocation in Excel",
  "Orientation Facilitator":        "Registers new hires for Day 1/2 orientation and updates calendar rosters",
  "IT Onboarding Agent":            "Reads ServiceNow tickets and recommends app bundles and device provisioning",
  "Excel Specialist":               "Reads and writes payroll, relocation, provisioning, and training workbooks",
};

const BAR_COLORS = [
  "var(--accent)",
  "var(--violet)",
  "var(--emerald)",
  "var(--amber)",
  "var(--rose)",
  "var(--cyan)",
];

export function AgentGrid({ agents }: Props) {
  if (!agents) return <div style={{ color: "var(--text-dim)", fontSize: 13 }}>Loading…</div>;

  return (
    <ul className="wf-grid-agents" role="list" style={{ listStyle: "none", padding: 0, margin: 0 }}>
      {agents.agents.map((agent, i) => (
        <li
          key={agent.name}
          className="wf-card"
          role="listitem"
          aria-label={`${agent.name}: ${AGENT_DESCRIPTIONS[agent.name] ?? ""}`}
        >
          <div className="wf-card-bar" style={{ background: BAR_COLORS[i % BAR_COLORS.length] }} aria-hidden="true" />
          <div className="wf-card-title" style={{ fontSize: 15 }}>{agent.name}</div>
          <div className="wf-card-desc" style={{ marginTop: 6, fontSize: 13 }}>
            {AGENT_DESCRIPTIONS[agent.name] ?? ""}
          </div>
          <div style={{ marginTop: 10, color: "var(--text-dim)", fontSize: 12 }}>
            {agent.tools.length} tools
          </div>
        </li>
      ))}
    </ul>
  );
}
