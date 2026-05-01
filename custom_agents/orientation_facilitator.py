from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    INTERVIEW_TRAINING_TOOL_PROMPT,
    MAX_TURNS_INTERVIEW_TRAINING,
    interview_training_excel_agent,
)

# TODO: Import tools that are requried.
# from tools import something

# TODO: Complete this orientation facilitator agent exercise.
# Expected work in this file:
# - Fill in the agent prompt so it can register new hires for orientation
#   activities and manager interview training when needed.
# - Define the structured output model returned to the manager agent.
# - Add the tools needed to inspect and update Outlook calendar events.
# - Choose the model and model settings for a tool-using specialist agent.
# - Keep the Day 2 department constants and Excel agent-as-tool pattern below.

DAY2_REQUIRED_DEPARTMENTS = (
    "CIR - Stakeholder Engagement (Olga's team)",
    "Finance - Tax",
    "Finance - Valuations",
    "Infrastructure & Renewable Resources",
    "Investment Strategy & Risk",
    "Legal Affairs",
    "Legal Affairs - Compliance",
    "Private Equity",
    "Public Markets - Active Equities",
    "Public Markets - Credit",
    "Public Markets - Fixed Income",
    "Public Markets - Partnership Portfolio",
    "Public Markets - Principal Credit/Private Debt",
    "Public Markets - Communications & Reporting",
    "Office of the CEO",
    "Office of the COO",
)
DAY2_REQUIRED_DEPARTMENTS_TEXT = "\n".join(
    f"- {department}" for department in DAY2_REQUIRED_DEPARTMENTS
)

# TODO: Write the orientation facilitator agent prompt.
#
# Hint: The prompt should tell the agent how to turn a manager handoff into
# orientation calendar updates and, when applicable, interview training tracking.
#
# Include guidance for:
# - The agent persona and the manager-provided employee fields it should expect.
# - How to use the Day 2 department list above to decide if Day 2 training applies.
# - How to find the correct Day 1 and Day 2 Outlook calendar events by date.
# - How to inspect an event before updating it.
# - How to avoid adding duplicate employee entries to calendar descriptions.
# - How to preserve existing Outlook event description content.
# - When manager interview training tracking is required.
# - How to handle tool failures, retries, and human escalation.
# - What the final structured response should summarize.
#
# Do not invent missing meetings, workbook sheets, roster entries, or employee
# details. Use available handoff values only.
ORIENTATION_FACILITATOR_AGENT_PROMPT = f"""
TODO
""".strip()


class OrientationFacilitatorOutput(BaseModel):
    """TODO: Define the structured response returned by the orientation facilitator.

    Fields to add:
    - employee: Full employee name processed by the workflow.
    - start_date: Employee start date used to locate orientation activities.
    - info: Short manager-facing orientation registration summary.
    - day_1_orientation_status: Whether Day 1 Orientation was added, already
      present, or failed.
    - day_2_training_status: Whether Day 2 training was added, not required,
      already present, or failed.
    - manager_interview_training_doc_status: Whether manager interview training
      tracking was updated, not applicable, or failed.
    - escalation_required: Whether a human needs to take over.
    - escalation_summary: Blocking step and error summary when escalation is needed.
    - errors: Any blocking errors, missing data, or tool limitations.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    # Hint: use Field descriptions to help the model produce reliable output.
    # Hint: constrain status fields to the allowed status values.
    pass


def create_orientation_facilitator_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the orientation facilitator agent."""
    return Agent(
        name="Orientation Facilitator Agent",
        instructions=ORIENTATION_FACILITATOR_AGENT_PROMPT,
        # TODO: Choose the model for this specialist agent.
        model="TODO_MODEL_NAME",
        # TODO: Add model settings appropriate for tool use in this workflow.
        model_settings=ModelSettings(),
        tools=[
            # TODO: Add the Outlook tools needed to find, read, and update events.
            # TODO: Add the interview training Excel specialist as an agent tool.
            # NOTE: This Excel capability is not a simple tool function. It wraps
            # another agent as a tool, and that agent has access to many Excel
            # operations. The orientation facilitator should ask it to update the
            # interview training workbook, not directly manipulate workbook rows here.
            # Hint: use the imported interview_training_excel_agent, give the tool a
            # clear name, pass the interview training tool prompt, limit its max turns
            # with the imported constant, and forward hooks.
            interview_training_excel_agent.as_tool(
                # TODO: Add the tool name.
                # TODO: Add the imported interview training tool prompt.
                # TODO: Add the imported interview training max-turns value.
                hooks=hooks, # This is important!
            ),
        ],
        output_type=OrientationFacilitatorOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
