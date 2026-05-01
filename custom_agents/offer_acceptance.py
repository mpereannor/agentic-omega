from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    MAX_TURNS_RELOCATION_TRACKER,
    RELOCATION_TRACKER_TOOL_PROMPT,
    relocation_excel_agent,
)

# TODO: Import tools that are requried.
# from tools import something

# TODO: Complete this offer acceptance agent exercise.
# Expected work in this file:
# - Fill in the agent prompt so it can process accepted offers for relocation
#   tracking and background check initiation.
# - Define the structured output model returned to the manager agent.
# - Add the tools needed to submit the background check and update the tracker.
# - Choose the model and model settings for a tool-using specialist agent.
# - Keep the relocation tracker constants and Excel agent-as-tool pattern below.

# TODO: Write the offer acceptance agent prompt.
#
# Hint: The prompt should tell the agent how to turn a manager handoff into HR
# operations for relocation tracking and Mintz background check initiation.
#
# Include guidance for:
# - The agent persona and the manager-provided candidate fields it should expect.
# - Which fields are required before submitting a background check.
# - When relocation tracking is required and when it is not applicable.
# - How to avoid duplicate relocation rows or duplicate background check cases.
# - What values must not be fabricated if a tool response does not return them.
# - How to handle tool failures, retries, and human escalation.
# - What the final structured response should summarize.
#
# Do not invent missing candidate, Mintz, or tracker details. Report missing or
# unavailable values clearly in the structured output.
OFFER_ACCEPTANCE_AGENT_PROMPT = f"""
TODO
""".strip()


class OfferAcceptanceOutput(BaseModel):
    """TODO: Define the structured response returned by the offer acceptance agent.

    Fields to add:
    - info: Short manager-facing outcome summary.
    - background_check_status: Whether the Mintz background check was submitted,
      already existed, or failed.
    - mintz_case_reference_id: Mintz case/reference ID if returned by the tool.
    - mintz_submission_timestamp: Submission timestamp if returned by the tool.
    - mintz_current_status: Current Mintz status when available.
    - relocation_tracker_status: Whether the relocation tracker row was created,
      updated, not applicable, or failed.
    - escalation_required: Whether a human needs to take over.
    - escalation_summary: Blocking step and error summary when escalation is needed.
    - errors: Any blocking errors, missing data, or tool limitations.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    # Hint: use Field descriptions to help the model produce reliable output.
    # Hint: constrain status fields to the allowed status values.
    pass


def create_offer_acceptance_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the offer acceptance processor agent."""
    return Agent(
        name="Offer Acceptance Processor Agent",
        instructions=OFFER_ACCEPTANCE_AGENT_PROMPT,
        # TODO: Choose the model for this specialist agent.
        model="TODO_MODEL_NAME",
        # TODO: Add model settings appropriate for tool use in this workflow.
        model_settings=ModelSettings(),
        tools=[
            # TODO: Add the Mintz background check submission tool.
            # TODO: Add the relocation tracker Excel specialist as an agent tool.
            # NOTE: This Excel capability is not a simple tool function. It wraps
            # another agent as a tool, and that agent has access to many Excel
            # operations. The offer acceptance agent should ask it to update the
            # relocation tracker, not directly manipulate workbook rows here.
            # Hint: use the imported relocation_excel_agent, give the tool a clear
            # name, pass the relocation tracker tool prompt, limit its max turns
            # with the imported constant, and forward hooks.
            relocation_excel_agent.as_tool(
                # TODO: Add the tool name.
                # TODO: Add the imported relocation tracker tool prompt.
                # TODO: Add the imported relocation tracker max-turns value.
                hooks=hooks, # This is important!
            ),
        ],
        output_type=OfferAcceptanceOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
