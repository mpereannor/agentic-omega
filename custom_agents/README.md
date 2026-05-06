# Custom Agents

This package defines the BCI HR onboarding agent graph. `Manager Agent` is the orchestrator. Domain specialists and workbook specialists are exposed through `agent.as_tool(...)` so the manager can call them like tools while telemetry still records each agent separately.

## Agent Diagram

```mermaid
flowchart TD
    Manager["Manager Agent"]
    Offer["Offer Acceptance Processor Agent"]
    Orientation["Orientation Facilitator Agent"]
    IT["IT Onboarding Agent"]
    PayrollExcel["Excel specialist agent"]
    RelocationExcel["Excel specialist agent"]
    InterviewExcel["Excel specialist agent"]
    ProvisioningExcel["Excel specialist agent"]

    Manager --> PayrollExcel
    Manager --> Offer
    Manager --> Orientation
    Manager --> IT
    Offer --> RelocationExcel
    Orientation --> InterviewExcel
    IT --> ProvisioningExcel
```

## Manager Agent

Defined in `manager.py`.

Purpose:

- Reads or consumes inbound Outlook email payloads.
- Classifies emails into one supported HR onboarding type.
- Coordinates Workday, Outlook, email templates, payroll dates, offer acceptance, orientation, and IT onboarding.
- Returns `ManagerOutput` with `summary`, `status`, `email_type`, `actions`, `gaps`, and `escalation_summary`.

Supported email types:

- `Offer Acceptance`
- `Background Check Completion`
- `Reference Check Completion`
- `Start Date Confirmation`
- `Department New Hire Announcement or Bypass Decision`
- `ServiceNow Ticket Creation`
- `Interview Notes`

### Tools

- `email_template_loader_tool`: loads approved markdown email templates before outbound messages.
- `read_outlook_email_tool`: reads a mock inbound Outlook email by ID.
- `send_outlook_email_tool`: sends a mock outbound Outlook email.
- `read_candidate_details_workday_tool`: reads candidate and requisition details from mock Workday data.
- `move_to_hire_workday_tool`: moves a candidate to hire in mock Workday data.
- `update_candidate_profile_tool`: appends notes and attachment metadata to the mock Workday profile.
- `create_workday_org_tool`: submits a mock supervisory org creation request for manager hires.
- `payroll_start_dates_excel_agent`: reads payroll start-date options from the payroll workbook.
- `offer_acceptance_processor_agent`: delegates offer acceptance downstream processing.
- `orientation_facilitator_agent`: delegates orientation roster and interview training setup.
- `it_onboarding_agent`: delegates provisioning recommendation and ServiceNow ticket update work.

### Guardrails

- `prompt_injection_and_malware_guardrail`: manager input guardrail for prompt injection and malware-style instructions.
- `read_outlook_email_tool` output guardrails: prompt-injection/malware and request relevance.
- `send_outlook_email_tool` input guardrail: content moderation.
- `update_candidate_profile_tool` input guardrail: content moderation.

## Offer Acceptance Processor Agent

Defined in `offer_acceptance.py`.

Purpose:

- Handles downstream offer-acceptance steps for the manager.
- Starts the mock Mintz background check when required fields exist.
- Updates the relocation tracker only when relocation is required.
- Returns `OfferAcceptanceOutput` with background-check, relocation, escalation, and error status.

### Tools

- `submit_mintz_background_check_tool`: prints and returns a mock Mintz background-check submission.
- `relocation_tracker_excel_agent`: creates or updates the relocation tracker workbook row.

### Guardrails

- No agent-level guardrails are configured.
- `relocation_tracker_excel_agent` enforces workbook allowlist access through scoped Excel tools.

## Orientation Facilitator Agent

Defined in `orientation_facilitator.py`.

Purpose:

- Registers new hires for Day 1 Orientation.
- Adds Day 2 Orientation only for departments that require it.
- Updates manager interview training documentation for manager hires.
- Returns `OrientationFacilitatorOutput` with Day 1, Day 2, interview-training, escalation, and error status.

### Tools

- `list_outlook_events_tool`: lists mock orientation calendar events.
- `get_outlook_event_tool`: reads one mock orientation calendar event.
- `update_outlook_event_description_tool`: updates an event description with roster details.
- `interview_training_excel_agent`: creates or updates the manager interview training workbook row.

### Guardrails

- No agent-level guardrails are configured.
- `update_outlook_event_description_tool` input guardrail: content moderation.
- `interview_training_excel_agent` enforces workbook allowlist access through scoped Excel tools.

## IT Onboarding Agent

Defined in `it_onboarding.py`.

Purpose:

- Produces Service Desk provisioning recommendations for application access and mobile phone needs.
- Uses the provisioning matrix workbook as the primary source.
- Uses the persona library only as fallback or tie-breaker.
- Adds or confirms a structured recommendation block on the ServiceNow ticket.
- Returns `ITOnboardingOutput` with ticket, employee, match, provisioning, escalation, and error status.

### Tools

- `persona_library_loader_tool`: loads persona guidance when the matrix is ambiguous or incomplete.
- `list_servicenow_tickets_tool`: lists mock ServiceNow tickets.
- `get_servicenow_ticket_tool`: reads one mock ServiceNow ticket.
- `add_servicenow_ticket_comment_tool`: appends a recommendation comment to a mock ServiceNow ticket.
- `provisioning_matrix_excel_agent`: reads the provisioning matrix workbook.

### Guardrails

- No agent-level guardrails are configured.
- `list_servicenow_tickets_tool` output guardrail: prompt-injection/malware detection.
- `get_servicenow_ticket_tool` output guardrail: prompt-injection/malware detection.
- `add_servicenow_ticket_comment_tool` input guardrail: content moderation.
- `provisioning_matrix_excel_agent` enforces workbook allowlist access through scoped Excel tools.

## Excel Agent

Defined in `excel_specialist.py`.

Purpose:

- Creates reusable workbook specialists with scoped local Excel tools.
- Supports read-only and limited-write modes.
- Returns `ExcelAgentOutput` with `summary`, `workbooks`, `findings`, `changes`, and `gaps`.

### Tools

- Read-only Excel tools: workbook metadata, range reads, merged-cell reads, formula validation, range validation, and data-validation reads.
- Limited-write Excel tools: row insertion, row deletion, and targeted cell writes.
- Full Excel registry: formulas, formatting, charts, pivots, tables, workbook operations, worksheet operations, range operations, row operations, and column operations.

### Guardrails

- No agent-level guardrails are configured.
- Workbook allowlists restrict each Excel agent to configured absolute paths under `data/runtime/excels/`.
- Read-only agents cannot modify workbooks.
