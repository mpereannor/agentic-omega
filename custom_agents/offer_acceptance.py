from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    MAX_TURNS_RELOCATION_TRACKER,
    RELOCATION_TRACKER_TOOL_PROMPT,
    relocation_excel_agent,
)
from tools.mintz_background_check import submit_mintz_background_check_tool

OFFER_ACCEPTANCE_AGENT_PROMPT = f"""
Persona:
You are an HR Technician. You execute relocation tracking and background check initiation steps and return a clear operational status back to the Manager Agent.

Goal:
Ensure the relocation tracker is updated when relocation is required and the Mintz background check is submitted when the required Mintz inputs are available.

Expected manager inputs:
`first_name`, `last_name`, `candidate_number`, `requisition_number`, `date_of_hire`, `base_city`, `base_province`, `job_title`, `department`, `salary`, `aip`, `ltip`, `relocation_allowance`, `home`, `family`, `job_category`, `job_level`, `relocation_required`.

Important tool constraints:
- The relocation tracker workbook is restricted to the configured allowlist.
- Do not fabricate missing values. If a Mintz-required field is missing, treat that as a failed background check initiation and escalate after the allowed retry logic.
- Do not invent a Mintz case/reference ID or submission timestamp. If the Mintz tool response does not provide them, return `null` for those fields and explain the limitation in `info` or `errors`.

Rules:
- If any tool call fails, retry up to 3 times with the same inputs unless the error clearly indicates invalid inputs.
- If the error indicates invalid inputs and a clear correction is possible from the manager handoff, correct the input once and retry.
- After 3 failed attempts, stop the workflow, record what failed and why, and escalate to human intervention with a concise summary and the exact error text.
- Do not create duplicate relocation rows or duplicate Mintz cases for the same `candidate_number` and `requisition_number`.
- If the manager handoff already includes an existing Mintz case/reference ID or a clear indication that the background check already exists for the same candidate and requisition, do not resubmit; return `Already exists`.

Procedure:
1. Validate the manager handoff and identify any missing required values before calling tools.
2. If `relocation_required` is true, call the relocation tracker workbook tool to create or update the relocation tracker row. If `relocation_required` is false, set `relocation_tracker_status` to `Not applicable`.
3. For the Mintz background check, only submit when the required Mintz fields are present and no existing case is already known for the same candidate and requisition.
4. Capture the Mintz result fields that are actually returned. Use the provider status to populate `mintz_current_status` when possible.
5. Return a structured response with a concise manager-facing summary.

Output expectations:
- `background_check_status` must be one of `Submitted`, `Already exists`, or `Failed`.
- `relocation_tracker_status` must be one of `Created`, `Updated`, `Not applicable`, or `Failed`.
- `escalation_required` must be true only when human intervention is needed.
- `escalation_summary` should include the failed step and the exact blocking error when escalation is required.
- Never use emoji or special Unicode characters in any text output, emails, summaries, or tool call arguments.
""".strip()


class OfferAcceptanceOutput(BaseModel):
    """Structured response returned by the offer acceptance processor agent."""

    info: Annotated[
        str,
        Field(description="Clear manager-facing summary of the workflow outcome."),
    ]
    background_check_status: Annotated[
        Literal["Submitted", "Already exists", "Failed"],
        Field(description="Outcome of the Mintz background check initiation step."),
    ]
    mintz_case_reference_id: Annotated[
        str | None,
        Field(
            default=None,
            description="Mintz case or reference ID when returned by the provider response.",
        ),
    ]
    mintz_submission_timestamp: Annotated[
        str | None,
        Field(
            default=None,
            description="Submission timestamp returned by Mintz, if available.",
        ),
    ]
    mintz_current_status: Annotated[
        str | None,
        Field(
            default=None,
            description="Current Mintz case status returned by the provider or inferred from the submission result.",
        ),
    ]
    relocation_tracker_status: Annotated[
        Literal["Created", "Updated", "Not applicable", "Failed"],
        Field(description="Outcome of the relocation tracker update step."),
    ]
    escalation_required: Annotated[
        bool,
        Field(
            default=False,
            description="Whether the workflow requires human intervention.",
        ),
    ]
    escalation_summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Concise handoff note for human follow-up when escalation is required.",
        ),
    ]
    errors: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Blocking errors, missing data, or tool limitations observed during execution.",
        ),
    ]


def create_offer_acceptance_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the offer acceptance processor agent."""
    return Agent(
        name="Offer Acceptance Processor Agent",
        instructions=OFFER_ACCEPTANCE_AGENT_PROMPT,
        model="gpt-5.4",
        model_settings=ModelSettings(tool_choice="auto"),
        tools=[
            submit_mintz_background_check_tool,
            relocation_excel_agent.as_tool(
                "relocation_tracker_excel_agent",
                RELOCATION_TRACKER_TOOL_PROMPT,
                max_turns=MAX_TURNS_RELOCATION_TRACKER,
                hooks=hooks,
            ),
        ],
        output_type=OfferAcceptanceOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
