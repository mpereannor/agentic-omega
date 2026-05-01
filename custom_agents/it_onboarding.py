from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    MAX_TURNS_PROVISIONING_MATRIX,
    PROVISIONING_MATRIX_TOOL_PROMPT,
    provisioning_matrix_excel_agent,
)
# TODO: Import tools that are requried.
# from tools import something

# TODO: Complete this IT onboarding agent exercise.
# Expected work in this file:
# - Fill in the agent prompt so it can recommend application access and mobile
#   phone provisioning from a manager handoff.
# - Define the structured output model returned to the manager agent.
# - Add the tools needed to inspect supporting knowledge and update ServiceNow.
# - Choose the model and model settings for a tool-using specialist agent.
# - Keep the provisioning matrix constants and Excel agent-as-tool pattern below.

RECOMMENDATION_BLOCK_HEADER = "IT Onboarding Recommendation"

# TODO: Write the IT onboarding agent prompt.
#
# Hint: The prompt should tell the agent how to turn a manager handoff into an IT
# provisioning recommendation and a ServiceNow ticket update.
#
# Include guidance for:
# - The agent persona and the manager-provided employee fields it should expect.
# - Which knowledge source should be checked first for application and device access.
# - When the supporting persona library is allowed to be used.
# - How to inspect the ServiceNow ticket before writing any new recommendation.
# - How to avoid adding a duplicate recommendation block comment.
# - What details are safe and relevant for the Service Desk recommendation.
# - How to handle tool failures, retries, and human escalation.
# - What the final structured response should summarize.
#
# Do not make the agent recommend broad HR details. Keep the workflow focused on
# application access and mobile phone provisioning.
IT_ONBOARDING_AGENT_PROMPT = f"""
TODO
""".strip()


class ITOnboardingOutput(BaseModel):
    """TODO: Define the structured response returned by the IT onboarding agent.

    Fields to add:
    - ticket_number: ServiceNow ticket number processed by the workflow.
    - employee: Full employee name used in the recommendation.
    - info: Short manager-facing outcome summary.
    - match_basis: How the matrix/persona match was selected.
    - applications: Application access or bundles recommended for provisioning.
    - mobile_phone: Whether a mobile phone is required and any brief qualifier.
    - ticket_update_status: Whether the ServiceNow comment was added, already
      present, or failed.
    - escalation_required: Whether a human needs to take over.
    - escalation_summary: Blocking step and error summary when escalation is needed.
    - errors: Any blocking errors, missing data, or matching limitations.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    # Hint: use Field descriptions to help the model produce reliable output.
    # Hint: constrain ticket_update_status to the allowed status values.
    pass


def create_it_onboarding_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the IT onboarding agent."""
    return Agent(
        name="IT Onboarding Agent",
        instructions=IT_ONBOARDING_AGENT_PROMPT,
        # TODO: Choose the model for this specialist agent.
        model="TODO_MODEL_NAME",
        # TODO: Add model settings appropriate for tool use in this workflow.
        model_settings=ModelSettings(),
        tools=[
            # TODO: Add the persona-library tool if the matrix is ambiguous.
            # TODO: Add the ServiceNow tools needed to find, read, and update tickets.
            # TODO: Add the provisioning-matrix Excel specialist as an agent tool.
            # NOTE: This Excel capability is not a simple tool function. It wraps
            # another agent as a tool, and that agent has access to many Excel
            # operations. The onboarding agent should ask it to inspect the matrix,
            # not directly manipulate workbook rows here.
            # Hint: use the imported provisioning_matrix_excel_agent, give the tool
            # a clear name, pass the provisioning matrix tool prompt, limit its max
            # turns with the imported constant, and forward hooks.
            provisioning_matrix_excel_agent.as_tool(
                # TODO: Add the tool name.
                # TODO: Add the imported provisioning matrix tool prompt.
                # TODO: Add the imported provisioning matrix max-turns value.
                hooks=hooks, # This is important!
            ),
        ],
        output_type=ITOnboardingOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
