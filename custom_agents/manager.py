from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from guardrails import prompt_injection_and_malware_guardrail
from .excel_specialist import (
    MAX_TURNS_PAYROLL_DATES,
    PAYROLL_DATES_TOOL_PROMPT,
    payroll_dates_agent,
)
from .it_onboarding import create_it_onboarding_agent
from .offer_acceptance import create_offer_acceptance_agent
from .orientation_facilitator import create_orientation_facilitator_agent
from tools import (
    create_workday_org_tool,
    email_template_loader_tool,
    move_to_hire_workday_tool,
    read_candidate_details_workday_tool,
    read_outlook_email_tool,
    send_outlook_email_tool,
    update_candidate_profile_tool,
)

# TODO: Complete this manager agent exercise.
# Expected work in this file:
# - Fill in the manager prompt so it can classify onboarding emails and
#   orchestrate Workday, Outlook, payroll-date, and specialist-agent work.
# - Fill in the specialist agent-as-tool prompts below.
# - Create specialist agents inside create_manager_agent before they are wrapped
#   as tools, so they can be referenced in the agent-as-tools section.
# - Add regular tools and agent-as-tools to the tools list.
# - Add input and output guardrails once the workflow instructions are complete.
#
# For now, this file intentionally remains runnable as an echo-agent scaffold.
# The agent should return what it received without calling any tools.

PAYROLL_EMAIL = "payroll@bci.ca"
PRIVATE_EQUITY_ADMIN_EMAIL = "privateequityadmin.bcimc@bci.ca"
TECHNOLOGY_ADMIN_EMAIL = "technologyadmin@bci.ca"
CHELSEA_GAGNE_EMAIL = "Chelsea.gagne@bci.ca"
DAWN_TOWNS_EMAIL = "dawn.towns@bci.ca"
VALID_EMAIL_TYPES = (
    "Offer Acceptance",
    "Background Check Completion",
    "Reference Check Completion",
    "Start Date Confirmation",
    "Department New Hire Announcement or Bypass Decision",
    "ServiceNow Ticket Creation",
    "Interview Notes",
)
VALID_EMAIL_TYPES_TEXT = "\n".join(
    f"- {email_type}" for email_type in VALID_EMAIL_TYPES
)

# TODO: Write the manager agent prompt.
#
# Hint: The completed prompt should teach the manager agent to classify inbound
# onboarding emails, read and update Workday, send templated Outlook emails, and
# delegate work to specialist agents.
#
# Include guidance for:
# - The manager persona and the specialist agents it supervises.
# - The valid email types listed in VALID_EMAIL_TYPES.
# - Input handling for JSON payloads, message IDs, email metadata, and attachments.
# - Workday lookup and update rules using candidate and requisition numbers.
# - Email template loading before drafting or sending emails.
# - Category-specific procedures for offer acceptance, background check completion,
#   reference check completion, start date confirmation, department announcement,
#   interview notes, and ServiceNow ticket creation.
# - When to call each specialist agent-as-tool.
# - Payroll start-date lookup behavior.
# - Idempotency, duplicate suppression, safe recipient/CC rules, and sensitive data
#   handling.
# - Tool failure retries, escalation, and final structured output expectations.
#
# Keep the runnable scaffold below as an echo-agent until the workflow tools and
# guardrails are filled in.
MANAGER_AGENT_PROMPT = f"""
You are an echo-agent scaffold for the HR Manager workflow exercise.

Do not call tools. Repeat back what you received in the structured output.

Set:
- status: completed
- email_type: null
- actions: include that the input payload was echoed without tools
- gaps: empty list unless the input is unreadable
- escalation_summary: null
""".strip()


class ManagerOutput(BaseModel):
    """Summary of actions performed by the manager agent."""

    summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Short narrative of what was run and key outcomes.",
        ),
    ]
    status: Annotated[
        Literal["completed", "ignored", "failed"],
        Field(description="Overall workflow status for the processed email."),
    ]
    email_type: Annotated[
        str | None,
        Field(default=None, description="Final email classification when available."),
    ]
    actions: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Main workflow steps taken, skipped, or confirmed.",
        ),
    ]
    gaps: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Outstanding HR onboarding gaps, blockers, or follow-ups.",
        ),
    ]
    escalation_summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Concise escalation note when human follow-up is required.",
        ),
    ]


def create_manager_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the manager agent."""
    # TODO: Create specialist agents here before referencing them as tools below. (Don't forget hooks!)
    # offer_acceptance_agent
    # orientation_facilitator_agent
    # it_onboarding_agent

    return Agent(
        name="Manager Agent",
        instructions=MANAGER_AGENT_PROMPT,
        model="gpt-5.4",
        model_settings=ModelSettings(),
        tools=[
            # TODO: Regular tools.
            # Add the tools the manager needs for email templates, Outlook email
            # reading/sending, Workday candidate updates, moving candidates to hire,
            # and Workday org creation.

            # TODO: Agent-as-tools.
            # Add the payroll dates Excel specialist and the three custom
            # specialist agents as tools. These are agents wrapped as tools, not
            # simple function tools. Use clear tool names, pass each tool prompt,
            # set max_turns, and forward hooks.
            #
            # payroll_dates_agent.as_tool(), #(Don't forget hooks!)
            # TODO: Write the Offer Acceptance Processor Agent tool prompt here.
            # Hint: Explain when the manager should call this specialist and what
            # handoff fields it should pass after reading Workday.
            # Include candidate/requisition identifiers, hire, job, compensation,
            # relocation, home, family, job-level data, and helpful existing
            # background-check details when known.
            # offer_acceptance_agent.as_tool(), #(Don't forget hooks!)
            #
            # TODO: Write the Orientation Facilitator Agent tool prompt here.
            # Hint: Explain when the manager should call this specialist and what
            # orientation handoff fields it should pass. Include employee identity,
            # start date, job, department, office, manager, personal email, manager
            # status, and how to choose the best available start date.
            # orientation_facilitator_agent.as_tool(), #(Don't forget hooks!)
            #
            # TODO: Write the IT Onboarding Agent tool prompt here.
            # Hint: Explain when the manager should call this specialist and what
            # ServiceNow provisioning handoff fields it should pass. Include the
            # ticket number, employee, manager, job, department, and cost center;
            # remind the manager to read Workday first.
            # it_onboarding_agent.as_tool(), #(Don't forget hooks!)
        ],
        output_type=ManagerOutput,
        # TODO: Add input guardrails when the full manager workflow is enabled.
        input_guardrails=[],
        # TODO: Add output guardrails if the completed workflow needs them.
        output_guardrails=[],
    )
