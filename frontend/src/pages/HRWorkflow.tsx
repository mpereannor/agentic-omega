import "./HRWorkflow.css";

interface WorkflowStep {
  id: string;
  label: string;
  title: string;
  ai: boolean;
  actions: string[];
  data?: string[] | null;
  outputs?: string[] | null;
}

const STEP1: WorkflowStep = {
  id: "step1",
  label: "Step 1",
  title: "Offer Acceptance",
  ai: true,
  actions: [
    "Send acknowledgement emails to employee & hiring manager",
    "Include payroll if relocating",
    "Initiate background check in Workday",
    "If relocation: track expenses in Excel",
  ],
  data: [
    "Email from Employee",
    "Offer letter (Workday)",
    "Payroll Start Dates (Excel)",
    "Requisition (Workday)",
  ],
  outputs: [
    "Acknowledgement email to employee",
    "Email to hiring manager",
    "Background check initiated",
  ],
};

const STEP2A: WorkflowStep = {
  id: "step2a",
  label: "Step 2a",
  title: "Background Check",
  ai: true,
  actions: [
    "Wait for background check email",
    "Send results to recruiter & hiring manager",
    "Review flagged exceptions",
    "Determine next step (rescind, delay, or proceed)",
  ],
  data: ["Email from Mintz"],
  outputs: ["Emails to recruiter & hiring manager with outcome"],
};

const STEP2B: WorkflowStep = {
  id: "step2b",
  label: "Step 2b",
  title: "Reference Check",
  ai: false,
  actions: [
    "Manager calls references",
    "Manager informs HR of results (proceed or not proceed)",
  ],
  data: ["Reference information from recruiter", "Reference call template"],
  outputs: ["Email to HR with reference check outcome"],
};

const STEP2C: WorkflowStep = {
  id: "step2c",
  label: "Step 2c",
  title: "Start Date",
  ai: true,
  actions: [
    "Check if start date is in offer letter",
    "Draft email with possible start dates (payroll-aligned)",
    "Recruiter presents dates to employee",
    "Employee selects; recruiter informs HR technician",
  ],
  data: ["Payroll start dates from Workday"],
  outputs: ["Email to HR with confirmed start date"],
};

const STEP3: WorkflowStep = {
  id: "step3",
  label: "Step 3",
  title: "Pre-requisite Check",
  ai: true,
  actions: [
    "Review prerequisite emails",
    "Ensure background check, references & start date received",
    "If not all received in time: send follow-up emails",
    "If all prerequisites met: notify hiring manager",
  ],
  data: null,
  outputs: ["Hiring manager notified that prerequisites are met"],
};

const STEP4: WorkflowStep = {
  id: "step4",
  label: "Step 4",
  title: "Department Announcement",
  ai: false,
  actions: [
    "Manager informs department of new hire & CC's HR technician",
  ],
  data: null,
  outputs: ["Email from hiring manager"],
};

const STEP5A: WorkflowStep = {
  id: "step5a",
  label: "Step 5a",
  title: "Move to Hire & Update Workday",
  ai: true,
  actions: [
    "Move to hire in Workday",
    "Double-check compensation, bonus, job profile",
    "Update Workday profile (references, interview notes)",
    "Flag exceptions (bonus, vacation, on-call eligibility)",
    "If manager: create supervisory org",
  ],
  data: ["Offer letter", "Recruitment files", "Recruiter"],
  outputs: [
    "Annual User Request created in ServiceNow",
    "ServiceNow email to HR technician with ticket number",
  ],
};

const STEP5B: WorkflowStep = {
  id: "step5b",
  label: "Step 5b",
  title: "Orientation + Training",
  ai: true,
  actions: [
    "Add employee to Day 1 orientation",
    "If required: add to Day 2 orientation (financial crime)",
    "If manager: add to interview training waitlist",
    "Send welcome email with EX, WSIB, First Conditions",
  ],
  data: [
    "Day 1 orientation spreadsheet",
    "Recruitment files / offer letter",
    "New hire welcome template",
  ],
  outputs: ["Welcome email sent", "Orientation invites sent"],
};

const STEP6: WorkflowStep = {
  id: "step6",
  label: "Step 6",
  title: "ServiceNow Equipment Handling",
  ai: false,
  actions: [
    "Review email with ServiceNow ticket information",
    "Update BCI Equipment handling field in ServiceNow",
  ],
  data: ["Email from ServiceNow with ticket number", "Offer letter"],
  outputs: ["ServiceNow ticket updated with equipment handling field"],
};

const STEP7: WorkflowStep = {
  id: "step7",
  label: "Step 7",
  title: "M365 Account Creation",
  ai: false,
  actions: ["IT creates M365 account with company email"],
  data: null,
  outputs: ["ServiceNow ticket updated with equipment handling field"],
};

const STEP8: WorkflowStep = {
  id: "step8",
  label: "Step 8",
  title: "Provisioning Recommendation",
  ai: true,
  actions: [
    "Receive M365 account creation confirmation",
    "Review offer letter & determine role/persona",
    "Look up persona in access matrix",
    "Recommend systems employee should be provisioned with",
    "Create ServiceNow request ticket with child tickets",
  ],
  data: [
    "Email confirming M365 account creation",
    "Persona-based access matrix",
  ],
  outputs: ["ServiceNow provisioning request with child tickets per system"],
};

// ── Sub-components ─────────────────────────────────────────────────────────────

function Connector({ index }: { index: number }) {
  return (
    <div
      className="wfp-conn"
      style={{ "--ci": index } as React.CSSProperties}
      aria-hidden="true"
    >
      <svg viewBox="0 0 48 20" className="wfp-conn__svg">
        <defs>
          <marker
            id={`wfp-arrow-${index}`}
            markerWidth="5"
            markerHeight="5"
            refX="4"
            refY="2.5"
            orient="auto"
          >
            <polygon points="0 0, 5 2.5, 0 5" className="wfp-conn__arrowhead" />
          </marker>
        </defs>
        <line x1="2" y1="10" x2="40" y2="10" className="wfp-conn__line" />
        <line
          x1="40"
          y1="10"
          x2="44"
          y2="10"
          className="wfp-conn__tip"
          markerEnd={`url(#wfp-arrow-${index})`}
        />
      </svg>
      {[0, 1, 2].map((p) => (
        <div
          key={p}
          className="wfp-conn__particle"
          style={
            { "--pd": `${index * 0.4 + p * 0.75}s` } as React.CSSProperties
          }
        />
      ))}
    </div>
  );
}

function StepColumn({
  step,
  colIndex,
}: {
  step: WorkflowStep;
  colIndex: number;
}) {
  return (
    <div className="wfp-step-col">
      <span className="wfp-step-badge">{step.label}</span>
      <span className="wfp-step-title">{step.title}</span>
      {step.ai && (
        <div className="wfp-brain">
          <span className="wfp-brain__icon">🧠</span>
          <span>AI Agent</span>
        </div>
      )}
      <div
        className="wfp-action-card"
        style={{ "--i": colIndex } as React.CSSProperties}
      >
        <div className="wfp-card-type wfp-card-type--amber">Agent Actions</div>
        <ul className="wfp-card-list wfp-card-list--amber">
          {step.actions.map((a, i) => (
            <li key={i}>{a}</li>
          ))}
        </ul>
      </div>
      {step.data && (
        <>
          <div className="wfp-vert-conn wfp-vert-conn--violet" />
          <div
            className="wfp-data-card"
            style={{ "--i": colIndex } as React.CSSProperties}
          >
            <div className="wfp-card-type wfp-card-type--violet">
              Data Sources
            </div>
            <ul className="wfp-card-list wfp-card-list--violet">
              {step.data.map((d, i) => (
                <li key={i}>{d}</li>
              ))}
            </ul>
          </div>
        </>
      )}
      {step.outputs && (
        <>
          <div className="wfp-vert-conn" />
          <div
            className="wfp-output-card"
            style={{ "--i": colIndex } as React.CSSProperties}
          >
            <div className="wfp-card-type wfp-card-type--cyan">Outputs</div>
            <ul className="wfp-card-list wfp-card-list--cyan">
              {step.outputs.map((o, i) => (
                <li key={i}>{o}</li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}

function BranchColumn({
  steps,
  startColIndex,
}: {
  steps: WorkflowStep[];
  startColIndex: number;
}) {
  return (
    <div className="wfp-branch-col">
      {steps.map((step, i) => (
        <div key={step.id} className="wfp-branch-item">
          <StepColumn step={step} colIndex={startColIndex + i} />
        </div>
      ))}
    </div>
  );
}

// ── Page ───────────────────────────────────────────────────────────────────────

export default function HRWorkflow() {
  return (
    <div className="wfp-page">
      <div className="wfp-header">
        <p className="wfp-header__eyebrow">hr onboarding · pipeline</p>
        <h1 className="wfp-header__title">Workflow Overview</h1>
        <p className="wfp-header__sub">
          End-to-end HR onboarding — offer acceptance through system
          provisioning
        </p>
      </div>

      <div className="wfp-legend">
        <div className="wfp-legend-item">
          <div
            className="wfp-legend-swatch"
            style={{
              background: "rgba(245,158,11,0.18)",
              border: "1px solid rgba(245,158,11,0.45)",
              borderLeft: "3px solid rgba(245,158,11,0.7)",
            }}
          />
          <span>Agent Actions</span>
        </div>
        <div className="wfp-legend-item">
          <div
            className="wfp-legend-swatch"
            style={{
              background: "transparent",
              border: "1px dashed rgba(157,115,248,0.5)",
            }}
          />
          <span>Data Sources</span>
        </div>
        <div className="wfp-legend-item">
          <div
            className="wfp-legend-swatch"
            style={{
              background: "transparent",
              border: "1px dashed rgba(0,180,197,0.45)",
            }}
          />
          <span>Outputs</span>
        </div>
        <div className="wfp-legend-item">
          <div
            className="wfp-legend-swatch"
            style={{
              background: "rgba(16,185,129,0.12)",
              border: "1px solid rgba(16,185,129,0.35)",
              borderRadius: 999,
            }}
          />
          <span>Step Label</span>
        </div>
        <div className="wfp-legend-item">
          <span style={{ fontSize: 14 }}>🧠</span>
          <span>AI Agent</span>
        </div>
      </div>

      <div className="wfp-section-label">
        pipeline · 8 steps · 5 ai-driven steps
      </div>

      <div className="wfp-pipeline">
        {/* Step 1: Offer Acceptance */}
        <StepColumn step={STEP1} colIndex={0} />

        <div className="wfp-conn-wrap">
          <Connector index={0} />
        </div>

        {/* Steps 2a / 2b / 2c (parallel) */}
        <BranchColumn
          steps={[STEP2A, STEP2B, STEP2C]}
          startColIndex={1}
        />

        <div className="wfp-conn-wrap">
          <Connector index={4} />
        </div>

        {/* Step 3: Pre-requisite Check */}
        <StepColumn step={STEP3} colIndex={5} />

        <div className="wfp-conn-wrap">
          <Connector index={5} />
        </div>

        {/* Step 4: Department Announcement */}
        <StepColumn step={STEP4} colIndex={6} />

        <div className="wfp-conn-wrap">
          <Connector index={6} />
        </div>

        {/* Steps 5a / 5b (parallel) */}
        <BranchColumn steps={[STEP5A, STEP5B]} startColIndex={7} />

        <div className="wfp-conn-wrap">
          <Connector index={9} />
        </div>

        {/* Step 6: ServiceNow Equipment */}
        <StepColumn step={STEP6} colIndex={10} />

        <div className="wfp-conn-wrap">
          <Connector index={10} />
        </div>

        {/* Step 7: M365 Account */}
        <StepColumn step={STEP7} colIndex={11} />

        <div className="wfp-conn-wrap">
          <Connector index={11} />
        </div>

        {/* Step 8: Provisioning Recommendation */}
        <StepColumn step={STEP8} colIndex={12} />
      </div>
    </div>
  );
}
