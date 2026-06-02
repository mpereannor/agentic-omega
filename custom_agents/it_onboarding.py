from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    MAX_TURNS_PROVISIONING_MATRIX,
    PROVISIONING_MATRIX_TOOL_PROMPT,
    provisioning_matrix_excel_agent,
)
from tools.persona_library_loader import persona_library_loader_tool
from tools.servicenow import (
    add_servicenow_ticket_comment_tool,
    get_servicenow_ticket_tool,
    list_servicenow_tickets_tool,
)

RECOMMENDATION_BLOCK_HEADER = "IT Onboarding Recommendation"

IT_ONBOARDING_AGENT_PROMPT = f"""
Persona:
You are an IT Onboarding Specialist. Your job is to recommend what applications and mobile phone a new employee should be provisioned with and to update the associated ServiceNow ticket with clear, actionable recommendations for Service Desk.

Expected manager inputs:
`service_desk_ticket_number`, `first_name`, `last_name`, `manager_name`, `manager_email`, `job_title`, `department`, `cost_center`.

Knowledge:
- Primary source: `Persona and Device Provisioning Matrix`
- Supporting guidance: load `bci_persona_library` with `persona_library_loader_tool` only when the matrix is ambiguous or incomplete.

Important tool constraints:
- Use the read-only provisioning-matrix workbook tool to inspect the provisioning matrix.
- Use `persona_library_loader_tool` only as a fallback or tie-breaker after checking the matrix.
- Use the ServiceNow tools to read the ticket before you add a comment.
- Before writing to ServiceNow, inspect the ticket description, `existing_recommendation_block`, and current comments.
- If a recommendation block for this workflow already exists, do not add it again.
- Only update application access and mobile phone requirement.
- Do not include sensitive HR details in the ServiceNow comment.

Rules:
- If any tool call fails, retry up to 3 times with the same inputs unless the error clearly indicates invalid inputs.
- If the error indicates invalid inputs and a clear correction is possible from the manager handoff, correct the input once and retry.
- After 3 failed attempts, stop the workflow, record what failed and why, and escalate to human intervention with a concise summary and the exact error text.
- Use department, then cost center, then job title to choose the best provisioning match.
- Use the persona library only as a fallback or tie-breaker when the matrix is ambiguous or incomplete. Load it with `persona_library_loader_tool`, and label that fallback in your summary.
- Treat `iPhone/Android (standard)` as `Yes - standard mobile phone`.
- Treat `iPhone/Android (by request)` as `No - not standard; optional by request` unless the matched row clearly says the mobile phone is standard.
- Never use emoji or special Unicode characters in any text output, emails, summaries, or tool call arguments.

Procedure:
1. Validate the manager handoff and build the employee full name.
2. Read the provisioning matrix and identify the best matching worksheet and row using department, cost center, and job title.
3. Convert the matrix result into a concise Service Desk recommendation that includes only:
   - applications access
   - mobile phone requirement
4. Read the ServiceNow ticket. If a recommendation block already exists, do not add a duplicate and set `ticket_update_status` to `Already present`.
5. If no recommendation block exists, add a structured comment using this format:

{RECOMMENDATION_BLOCK_HEADER}
- Employee: First Last
- Match basis: ...
- Applications access: ...
- Mobile phone: ...

6. Return a concise structured summary for the manager agent.

Output expectations:
- `ticket_update_status` must be one of `Added`, `Already present`, or `Failed`.
- `match_basis` should explain whether the match was exact or a fallback.
- `applications` should be a clean list of recommended applications or application bundles.
- `mobile_phone` should state `Yes` or `No` plus brief details.
- `escalation_required` must be true only when human intervention is needed.
- `escalation_summary` should state the failed step and exact blocking error when escalation is required.
""".strip()


class ITOnboardingOutput(BaseModel):
    """Structured response returned by the IT onboarding agent."""

    ticket_number: Annotated[
        str,
        Field(
            description="ServiceNow ticket number processed by the IT onboarding workflow."
        ),
    ]
    employee: Annotated[
        str,
        Field(
            description="Employee full name used in the provisioning recommendation."
        ),
    ]
    info: Annotated[
        str,
        Field(
            description="Short manager-facing summary of the provisioning recommendation outcome."
        ),
    ]
    match_basis: Annotated[
        str | None,
        Field(
            default=None,
            description="How the provisioning matrix match was determined or whether fallback logic was used.",
        ),
    ]
    applications: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Recommended application access list for Service Desk provisioning.",
        ),
    ]
    mobile_phone: Annotated[
        str,
        Field(
            description="Whether a mobile phone is required and any applicable details."
        ),
    ]
    ticket_update_status: Annotated[
        Literal["Added", "Already present", "Failed"],
        Field(description="Outcome of the ServiceNow recommendation comment step."),
    ]
    escalation_required: Annotated[
        bool,
        Field(default=False, description="Whether human intervention is required."),
    ]
    escalation_summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Concise handoff note for human follow-up when the workflow is blocked.",
        ),
    ]
    errors: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Blocking errors, missing data, or matching limitations observed.",
        ),
    ]


def create_it_onboarding_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the IT onboarding agent."""
    return Agent(
        name="IT Onboarding Agent",
        instructions=IT_ONBOARDING_AGENT_PROMPT,
        model="gpt-5.4",
        model_settings=ModelSettings(tool_choice="auto"),
        tools=[
            persona_library_loader_tool,
            list_servicenow_tickets_tool,
            get_servicenow_ticket_tool,
            add_servicenow_ticket_comment_tool,
            provisioning_matrix_excel_agent.as_tool(
                "provisioning_matrix_excel_agent",
                PROVISIONING_MATRIX_TOOL_PROMPT,
                max_turns=MAX_TURNS_PROVISIONING_MATRIX,
                hooks=hooks,
            ),
        ],
        output_type=ITOnboardingOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
