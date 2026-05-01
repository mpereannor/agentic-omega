# Data

This directory contains the source fixtures that drive the local HR onboarding scenarios. The workflow reads scenario payloads from `data/scenarios.json`, resolves email IDs through `data/emails.json`, then uses candidate, ticket, calendar, template, persona, and workbook fixtures to execute the onboarding flow.

## Scenario Data Connection

```mermaid
%%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
flowchart TD
    Scenarios["data/scenarios.json<br/>ordered scenario payloads"] --> Emails["data/emails.json<br/>mock Outlook emails"]
    Emails --> Manager["Manager Agent<br/>classification and orchestration"]
    Manager --> Workday["workday_candidate_info.json<br/>candidate and requisition context"]
    Manager --> ServiceNow["servicenow_ticket_info.json<br/>ticket context"]
    Manager --> OutlookEvents["outlook_orientation_events.json<br/>orientation rosters"]
    Manager --> Templates["email_templates/*.md<br/>approved outbound email text"]
    Manager --> Workbooks["excels/*.xlsx<br/>payroll, relocation, provisioning, training"]
    Manager --> Personas["BCI_Persona_Library_v1.0_prepended.md<br/>IT fallback guidance"]
```

## Scenario Definitions

- `data/scenarios.json`: defines scenario IDs, descriptions, related fixture references, and the ordered email payload list.
- `emails` entries: each scenario email entry is a small payload that points to an email record by ID.
- Scenario order matters because `main.py` reuses one session across the email sequence and the manager tracks prerequisites across the case.
- Scenario records should reference only data that exists in the other fixture files.

## Email Fixtures

- `data/emails.json`: stores mock Outlook email records keyed by email ID.
- Email records provide the manager's initial classification evidence: sender, recipients, subject, body, candidate keys, ticket numbers, and attachments.
- Email records connect scenarios to Workday through `candidate_number` and `requisition_number`.
- Email records connect ServiceNow workflows through `service_desk_ticket_number` when present.

## Workday Fixtures

- `data/workday_candidate_info.json`: source Workday candidate and requisition records.
- Runtime copy: `data/runtime/workday_candidate_info.json`.
- Records are keyed by `candidate_number|requisition_number`.
- Workday data provides job, department, start date, manager, recruiter, HR, department admin, relocation, and hire flags used by downstream agents.

## ServiceNow Fixtures

- `data/servicenow_ticket_info.json`: source ServiceNow request-item records.
- Runtime copy: `data/runtime/servicenow_ticket_info.json`.
- Records are keyed by ticket number.
- ServiceNow data provides ticket descriptions, requesters, comments, and existing recommendation blocks used by IT onboarding.

## Outlook Orientation Fixtures

- `data/outlook_orientation_events.json`: source mock calendar events.
- Runtime copy: `data/runtime/outlook_orientation_events.json`.
- Records are keyed by event ID.
- Orientation data provides Day 1 and Day 2 event descriptions that the orientation facilitator reads before making roster updates.

## Template And Persona Fixtures

- `data/email_templates/`: markdown templates loaded before outbound workflow emails.
- `data/BCI_Persona_Library_v1.0_prepended.md`: persona guidance used by IT onboarding only when the provisioning matrix needs fallback or tie-breaker context.
- `data/Personas + Provisioning.csv`: CSV source for the generated persona/provisioning workbook.

## Workbook Fixtures

- `data/excels/`: source Excel workbooks.
- Runtime copy: `data/runtime/excels/`.
- Payroll workbook supports start-date option lookup.
- Relocation workbook supports relocation hire tracking.
- Provisioning matrix workbook supports IT application and mobile-phone recommendations.
- Interview training workbook supports manager interview training tracking.

## Runtime Copies

- `data/runtime/` is the mutable working copy used by tools.
- Runtime files are rebuilt from source fixtures by `scripts/reset_runtime_data.py`.
- Runtime files are ignored by git and should not be treated as source data.
- Tool side effects should write to runtime copies, not source fixtures.

## Alignment Rules

- Keep scenario email IDs aligned with `data/emails.json`.
- Keep candidate and requisition keys aligned between emails and Workday records.
- Keep ServiceNow ticket numbers aligned between emails and ServiceNow records.
- Keep orientation event references aligned with the source event fixture.
- Keep workbook names aligned with the allowlisted paths in `custom_agents/excel_specialist.py`.
