import type { ManualStep, ManualStepSystem } from "../api/types";

type StepDef = Omit<ManualStep, "status">;
type ToolEntry = { toolName: string; system: ManualStepSystem; excelFile?: string };

function step(
  id: string,
  label: string,
  description: string,
  tools: ToolEntry[]
): StepDef {
  return { id, label, description, tools: tools.map((t) => ({ ...t })) };
}

// ── Excel file lookup ─────────────────────────────────────────────────────────

export const TOOL_EXCEL_FILE: Record<string, string> = {
  relocation_excel_agent:          "Relocation_Hire.xlsx",
  payroll_dates_agent:             "Payroll_BiWeekly_Start Dates 2026.xlsx",
  interview_training_excel_agent:  "Waitlist - Interview Training at BCI.xlsx",
  provisioning_matrix_excel_agent: "Persona and Device Provisioning Matrix.xlsx",
};

// ── Offer Acceptance ─────────────────────────────────────────────────────────
const OFFER_ACCEPTANCE: StepDef[] = [
  step("read-email", "Read Email",
    "Agent reads the incoming offer acceptance email from Outlook.",
    [{ toolName: "read_outlook_email_tool", system: "Outlook" }]),

  step("fetch-candidate", "Fetch Candidate",
    "Agent retrieves candidate and requisition details from Workday.",
    [{ toolName: "read_candidate_details_workday_tool", system: "Workday" }]),

  step("background-check", "Submit Background Check",
    "Agent submits background screening via Mintz and logs relocation data in Excel.",
    [
      { toolName: "submit_mintz_background_check_tool", system: "Mintz" },
      { toolName: "relocation_excel_agent", system: "Excel", excelFile: "Relocation_Hire.xlsx" },
    ]),

  step("employee-ack", "Send Employee Acknowledgement",
    "Agent loads the email template and sends an acceptance confirmation to the candidate.",
    [
      { toolName: "email_template_loader_tool", system: "Outlook" },
      { toolName: "send_outlook_email_tool", system: "Outlook" },
    ]),

  step("notify-manager", "Notify Hiring Manager",
    "Agent fetches upcoming payroll start dates and emails the hiring manager with options.",
    [
      { toolName: "payroll_dates_agent", system: "Excel", excelFile: "Payroll_BiWeekly_Start Dates 2026.xlsx" },
      { toolName: "send_outlook_email_tool", system: "Outlook" },
    ]),
];

// ── Background Check Completion ───────────────────────────────────────────────
const BACKGROUND_CHECK: StepDef[] = [
  step("read-email", "Read Email",
    "Agent reads the background check completion email.",
    [{ toolName: "read_outlook_email_tool", system: "Outlook" }]),

  step("update-workday", "Update Workday Record",
    "Agent writes check results and notes to the candidate profile in Workday.",
    [{ toolName: "update_candidate_profile_tool", system: "Workday" }]),

  step("check-prereqs", "Check Prerequisites",
    "Agent reads candidate details to verify all prerequisites are met.",
    [{ toolName: "read_candidate_details_workday_tool", system: "Workday" }]),

  step("send-permission", "Send Announcement Permission",
    "Agent emails the hiring manager to approve the department announcement (when all prerequisites are complete).",
    [{ toolName: "send_outlook_email_tool", system: "Outlook" }]),
];

// ── Department Announcement / Go-Ahead ───────────────────────────────────────
const DEPT_ANNOUNCEMENT: StepDef[] = [
  step("read-email", "Read Email",
    "Agent reads the department announcement go-ahead email.",
    [{ toolName: "read_outlook_email_tool", system: "Outlook" }]),

  step("validate-prereqs", "Validate Prerequisites",
    "Agent re-validates all prerequisites in Workday before proceeding.",
    [{ toolName: "read_candidate_details_workday_tool", system: "Workday" }]),

  step("move-to-hire", "Move to Hire",
    "Agent transitions the candidate to hired status in Workday.",
    [{ toolName: "move_to_hire_workday_tool", system: "Workday" }]),

  step("schedule-orientation", "Schedule Orientation",
    "Agent checks calendar availability and registers the employee on orientation event rosters.",
    [
      { toolName: "list_outlook_events_tool", system: "Outlook" },
      { toolName: "update_outlook_event_description_tool", system: "Outlook" },
    ]),

  step("interview-training", "Update Interview Training",
    "Agent adds the employee (or manager) to the interview training waitlist in Excel.",
    [{ toolName: "interview_training_excel_agent", system: "Excel", excelFile: "Waitlist - Interview Training at BCI.xlsx" }]),

  step("it-provisioning", "IT Provisioning",
    "Agent reads the ServiceNow ticket and matches the employee to a row in the provisioning matrix.",
    [
      { toolName: "get_servicenow_ticket_tool", system: "ServiceNow" },
      { toolName: "provisioning_matrix_excel_agent", system: "Excel", excelFile: "Persona and Device Provisioning Matrix.xlsx" },
    ]),

  step("welcome-email", "Send Welcome Email",
    "Agent sends the official welcome email to the new employee.",
    [{ toolName: "send_outlook_email_tool", system: "Outlook" }]),
];

// ── IT / ServiceNow ───────────────────────────────────────────────────────────
const IT_SERVICENOW: StepDef[] = [
  step("read-ticket", "Read IT Ticket",
    "Agent lists and reads the relevant ServiceNow provisioning ticket.",
    [
      { toolName: "list_servicenow_tickets_tool", system: "ServiceNow" },
      { toolName: "get_servicenow_ticket_tool", system: "ServiceNow" },
    ]),

  step("load-matrix", "Load Provisioning Matrix",
    "Agent reads the provisioning matrix from Excel to determine software and access requirements.",
    [{ toolName: "provisioning_matrix_excel_agent", system: "Excel", excelFile: "Persona and Device Provisioning Matrix.xlsx" }]),

  step("add-recommendations", "Add Recommendations",
    "Agent posts structured provisioning recommendations as a comment on the ServiceNow ticket.",
    [{ toolName: "add_servicenow_ticket_comment_tool", system: "ServiceNow" }]),
];

// ── Guardrail ────────────────────────────────────────────────────────────────
const GUARDRAIL: StepDef[] = [
  step("guardrail-check", "Guardrail Check",
    "Agent reads the email and the request-relevance guardrail blocks processing — no HR actions are taken.",
    [{ toolName: "read_outlook_email_tool", system: "Outlook" }]),
];

// ── Scenario catalog ─────────────────────────────────────────────────────────

function prefix(steps: StepDef[], pfx: string): StepDef[] {
  return steps.map((s) => ({ ...s, id: `${pfx}-${s.id}`, tools: s.tools.map((t) => ({ ...t })) }));
}

const FULL_SEQUENCE: StepDef[] = [
  ...prefix(OFFER_ACCEPTANCE, "e1"),
  ...prefix(BACKGROUND_CHECK, "e2"),
  ...prefix(DEPT_ANNOUNCEMENT, "e3"),
  ...prefix(IT_SERVICENOW, "e4"),
];

export const SCENARIO_STEP_CATALOG: Record<string, StepDef[]> = {
  regular_employee_relocation_bypass_interview_notes: FULL_SEQUENCE,
  manager_no_relocation_department_announcement: FULL_SEQUENCE,
  regular_employee_day2_training_department_announcement: FULL_SEQUENCE,
  request_relevance_guardrail_irrelevant_email: GUARDRAIL,
};

export function makeInitialSteps(scenarioId: string): ManualStep[] {
  const catalog = SCENARIO_STEP_CATALOG[scenarioId] ?? FULL_SEQUENCE;
  return catalog.map((s) => ({
    ...s,
    tools: s.tools.map((t) => ({ ...t })),
    status: "pending" as const,
  }));
}
