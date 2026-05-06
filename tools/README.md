# Tools

This package contains local function tools used by the onboarding agents. Most tools are mocks backed by `data/` source fixtures or `data/runtime/` mutable copies.

## Outlook And Email Tools

### `read_outlook_email_tool`

- Location: `tools/outlook.py`.
- Used by: `Manager Agent`.
- Purpose: reads one mock Outlook email by email ID and returns normalized sender, recipients, subject, body, candidate keys, ticket number, and attachment metadata.
- Data source: `data/emails.json`.
- Guardrails: tool-output prompt-injection/malware check and request-relevance check.

### `send_outlook_email_tool`

- Location: `tools/outlook.py`.
- Used by: `Manager Agent`.
- Purpose: prints a mock Outlook dispatch and returns the sent email payload.
- Data source: no persisted source; this is a console-emitted mock send.
- Guardrails: tool-input content moderation.

### `list_outlook_events_tool`

- Location: `tools/outlook.py`.
- Used by: `Orientation Facilitator Agent`.
- Purpose: lists mock orientation calendar events sorted by start time.
- Data source: `data/runtime/outlook_orientation_events.json`.
- Guardrails: none configured.

### `get_outlook_event_tool`

- Location: `tools/outlook.py`.
- Used by: `Orientation Facilitator Agent`.
- Purpose: reads one mock orientation event so the agent can inspect the current roster before editing.
- Data source: `data/runtime/outlook_orientation_events.json`.
- Guardrails: none configured.

### `update_outlook_event_description_tool`

- Location: `tools/outlook.py`.
- Used by: `Orientation Facilitator Agent`.
- Purpose: replaces an orientation event description with the updated roster text.
- Data source: writes to `data/runtime/outlook_orientation_events.json`.
- Guardrails: tool-input content moderation.

## Email Template Tools

### `email_template_loader_tool`

- Location: `tools/email_template_loader.py`.
- Used by: `Manager Agent`.
- Purpose: loads an approved markdown email template before the manager drafts or sends outbound workflow emails.
- Data source: `data/email_templates/*.md`.
- Supported inputs: template identifiers such as `employee_acknowledgement`, `manager_acknowledgement`, `welcome_email`, `announcement_permission`, and `provisioning_guidance_update`.
- Guardrails: none configured.

## Workday Tools

### `read_candidate_details_workday_tool`

- Location: `tools/workday.py`.
- Used by: `Manager Agent`.
- Purpose: reads candidate and requisition context using `candidate_number` and `requisition_number`.
- Data source: `data/runtime/workday_candidate_info.json`.
- Keying: records are keyed by `candidate_number|requisition_number`.
- Guardrails: none configured.

### `move_to_hire_workday_tool`

- Location: `tools/workday.py`.
- Used by: `Manager Agent`.
- Purpose: updates the mock Workday candidate lifecycle to `Move to Hire`.
- Data source: writes to `data/runtime/workday_candidate_info.json`.
- Note: the misspelled tool name is current code behavior.
- Guardrails: none configured.

### `update_candidate_profile_tool`

- Location: `tools/workday.py`.
- Used by: `Manager Agent`.
- Purpose: appends a structured profile note and optional attachment metadata to the candidate profile.
- Data source: writes to `data/runtime/workday_candidate_info.json`.
- Typical use: interview notes and reference-check completion evidence.
- Guardrails: tool-input content moderation.

### `create_workday_org_tool`

- Location: `tools/workday.py`.
- Used by: `Manager Agent`.
- Purpose: prints and returns a mock supervisory org creation request for manager hires.
- Data source: no persisted source; this is a mock request payload.
- Guardrails: none configured.

## ServiceNow Tools

### `list_servicenow_tickets_tool`

- Location: `tools/servicenow.py`.
- Used by: `IT Onboarding Agent`.
- Purpose: lists mock ServiceNow request-item records.
- Data source: `data/runtime/servicenow_ticket_info.json`.
- Guardrails: tool-output prompt-injection/malware check.

### `get_servicenow_ticket_tool`

- Location: `tools/servicenow.py`.
- Used by: `IT Onboarding Agent`.
- Purpose: reads one ServiceNow ticket before the agent decides whether to add a recommendation comment.
- Data source: `data/runtime/servicenow_ticket_info.json`.
- Guardrails: tool-output prompt-injection/malware check.

### `add_servicenow_ticket_comment_tool`

- Location: `tools/servicenow.py`.
- Used by: `IT Onboarding Agent`.
- Purpose: appends a new comment to a mock ServiceNow ticket.
- Data source: writes to `data/runtime/servicenow_ticket_info.json`.
- Typical use: `IT Onboarding Recommendation` comment block.
- Guardrails: tool-input content moderation.

## Background Check Tools

### `submit_mintz_background_check_tool`

- Location: `tools/mintz_background_check.py`.
- Used by: `Offer Acceptance Processor Agent`.
- Purpose: prints and returns a mock Mintz background-check submission.
- Data source: no persisted source; this does not call a real Mintz API.
- Required inputs: first name, last name, and email.
- Guardrails: none configured.

## Persona Library Tools

### `persona_library_loader_tool`

- Location: `tools/persona_library_loader.py`.
- Used by: `IT Onboarding Agent`.
- Purpose: loads persona guidance when the provisioning matrix is ambiguous or incomplete.
- Data source: `data/BCI_Persona_Library_v1.0_prepended.md`.
- Supported input: `bci_persona_library`.
- Guardrails: none configured.

## Utility Tools

### `ask_human_input_tool`

- Location: `tools/ask_human_input.py`.
- Used by: exported for future human-in-the-loop workflows; not wired into the current manager agent.
- Purpose: pauses a terminal run and asks a human operator for a short text value.
- Data source: terminal input.
- Guardrails: none configured.

## Excel Tool Pack

- Location: `tools/excels/`.
- Used by: mostly `custom_agents/excel_specialist.py`, which wraps the low-level Excel tools inside scoped Excel specialist agents.
- Purpose: inspect and minimally edit local Excel workbooks for payroll dates, provisioning, relocation tracking, and interview training workflows.
- Access model: Excel agents scope calls to allowlisted absolute workbook paths under `data/runtime/excels/`.
- Documentation: see `tools/excels/README.md` for the Excel pack details.
- Current workflow agents: `payroll_start_dates_excel_agent`, `provisioning_matrix_excel_agent`, `relocation_tracker_excel_agent`, and `interview_training_excel_agent`.

## Tool Guardrail Coverage

- `content_moderation_guardrail`: protects outbound or persisted text inputs for email sends, event updates, Workday profile updates, and ServiceNow comments.
- `tool_prompt_injection_and_malware_guardrail`: protects Outlook email reads and ServiceNow ticket reads before agents reason over external-looking content.
- `request_relevance_guardrail`: protects Outlook email reads by blocking emails unrelated to HR onboarding.
- `sql_read_only_guardrail`: exported for future SQL tools, not attached to current tools.
