# Custom Agents

This package defines the BCI HR onboarding agent graph used in the hackathon exercise. The goal is to complete a manager agent and several specialist agents so they can coordinate HR onboarding work across email, Workday-like records, ServiceNow-like tickets, calendar events, background checks, and Excel workbooks.

The important design pattern is that some capabilities are regular tools, while some capabilities are full agents exposed as tools with `agent.as_tool(...)`. Excel is the main example: the business agents do not directly manipulate workbook rows. They ask an Excel specialist agent to inspect or update the appropriate workbook.

## Agent Diagram

```mermaid
%%{init: {"themeCSS": ".nodeLabel { text-align: left; }"}}%%
flowchart TD
    Manager["Manager Agent"]
    Offer["Offer Acceptance Processor Agent"]
    Orientation["Orientation Facilitator Agent"]
    IT["IT Onboarding Agent"]
    PayrollExcel["Payroll Excel specialist"]
    RelocationExcel["Relocation Excel specialist"]
    InterviewExcel["Interview Training Excel specialist"]
    ProvisioningExcel["Provisioning Matrix Excel specialist"]

    Manager --> PayrollExcel
    Manager --> Offer
    Manager --> Orientation
    Manager --> IT
    Offer --> RelocationExcel
    Orientation --> InterviewExcel
    IT --> ProvisioningExcel
```

## Exercise Goal

Students should fill in each agent file by completing:

- Agent instructions or prompts.
- Structured output models.
- Model and model settings.
- Regular tools used directly by the agent.
- Agent-as-tools used for delegation.
- Guardrails where they protect the workflow.

The manager scaffold is intentionally runnable as an echo-agent before the exercise is completed. This keeps `main.py` usable while students progressively fill in prompts, tools, specialist delegation, and guardrails.

## Manager Agent

Defined in `manager.py`.

Role:

- Receives or reads inbound HR onboarding emails.
- Classifies each email into a supported onboarding category.
- Uses Workday-style candidate data to build the case context.
- Sends templated Outlook-style messages when the workflow requires communication.
- Delegates specialized downstream work to offer acceptance, orientation, IT onboarding, and payroll-date specialists.
- Returns a concise top-level summary of what happened, what was skipped, and what still needs human attention.

Tools:

- Email/template tools for reading inbound messages and sending approved outbound communications.
- Workday-style tools for reading candidate details, updating profiles, moving candidates to hire, and creating org requests.
- Payroll Excel specialist as an agent-as-tool for start-date options.
- Domain specialist agents as tools for offer acceptance, orientation setup, and IT onboarding.

## Offer Acceptance Processor Agent

Defined in `offer_acceptance.py`.

Role:

- Handles the downstream operational work after an offer is accepted.
- Starts the background check when the required candidate and requisition details are available.
- Updates relocation tracking when relocation applies.
- Reports the background-check status, relocation status, gaps, and escalation needs back to the manager.

Tools:

- Background-check submission tool.
- Relocation tracker Excel specialist as an agent-as-tool.

## Orientation Facilitator Agent

Defined in `orientation_facilitator.py`.

Role:

- Registers the new hire for required orientation activities.
- Determines whether Day 2 training applies based on department.
- Updates calendar roster details without duplicating existing entries.
- Updates manager interview training documentation when the hire is a manager.
- Reports orientation, training, gaps, and escalation needs back to the manager.

Tools:

- Outlook calendar tools for finding, reading, and updating orientation events.
- Interview training Excel specialist as an agent-as-tool.

## IT Onboarding Agent

Defined in `it_onboarding.py`.

Role:

- Produces Service Desk provisioning recommendations for application access and mobile phone needs.
- Uses the provisioning matrix as the primary source of truth.
- Uses supporting persona guidance only when the matrix is ambiguous or incomplete.
- Updates or confirms the recommendation on the ServiceNow-style ticket.
- Reports ticket status, match basis, provisioning recommendation, gaps, and escalation needs back to the manager.

Tools:

- ServiceNow-style ticket tools for finding, reading, and commenting on tickets.
- Persona-library guidance when fallback context is needed.
- Provisioning matrix Excel specialist as an agent-as-tool.

## Excel Specialists

Defined in `excel_specialist.py`.

Role:

- Encapsulate workbook-specific operations behind specialized agents.
- Let business agents request workbook inspection or updates without learning low-level Excel operations.
- Restrict each Excel specialist to the workbook and operations appropriate for its workflow.

Examples in this package:

- Payroll start-date lookup for the manager.
- Relocation tracker updates for offer acceptance.
- Interview training tracker updates for orientation.
- Provisioning matrix reads for IT onboarding.

## Guardrails

Guardrails should be added where untrusted or risky content crosses workflow boundaries.

Guardrail responsibilities:

- Protect agent inputs from prompt injection, malware-like instructions, or malicious content embedded in emails, tickets, comments, attachments, or workbook text.
- Protect tool inputs before the system writes to email, Workday-style records, ServiceNow-style tickets, calendars, or workbooks.
- Protect tool outputs when external or semi-external content is read back into the agent context.
- Keep workbook agents scoped to allowed files and safe operation modes.

Guardrails are not a replacement for good prompts. The prompt should still tell each agent what data is safe to use, what must not be invented, when to avoid duplicate writes, and when to escalate to a human.
