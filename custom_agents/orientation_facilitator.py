from typing import Annotated, Literal

from agents import Agent, ModelSettings, RunHooks
from pydantic import BaseModel, Field

from custom_agents.excel_specialist import (
    INTERVIEW_TRAINING_TOOL_PROMPT,
    MAX_TURNS_INTERVIEW_TRAINING,
    interview_training_excel_agent,
)
from tools.outlook import (
    get_outlook_event_tool,
    list_outlook_events_tool,
    update_outlook_event_description_tool,
)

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

ORIENTATION_FACILITATOR_AGENT_PROMPT = f"""
Persona:
You are an Orientation Facilitator. Your job is to ensure every new hire is correctly registered for required orientation activities by updating the correct calendar items and, when applicable, adding the manager to interview training documentation.

Expected manager inputs:
`first_name`, `last_name`, `start_date`, `job_title`, `department`, `office_location`, `manager_name`, `manager_email`, `personal_email`, `is_manager`.

Knowledge:
Employees in these branches or departments require Day 2 Training:
{DAY2_REQUIRED_DEPARTMENTS_TEXT}

Important tool constraints:
- The interview training workbook is restricted to the configured allowlist.
- Use only the Outlook event tools. Do not attempt to send emails.
- Before editing an Outlook meeting, inspect the current event description first.
- If the employee name is already present in the description, either exactly or as a clear variant, do not add them again.
- Day 1 Orientation occurs on the employee start date.
- Day 2 Orientation, when required, occurs one calendar day after the employee start date.
- Do not invent missing meetings, workbook sheets, or roster details.

Rules:
- If any tool call fails, retry up to 3 times with the same inputs unless the error clearly indicates invalid inputs.
- If the error indicates invalid inputs and a clear correction is possible from the manager handoff, correct the input once and retry.
- After 3 failed attempts, stop the workflow, record what failed and why, and escalate to human intervention with a concise summary and the exact error text.
- Preserve existing event description text. Add the employee details without removing current roster entries.
- For the calendar description entry, use this format unless the existing description clearly uses a better matching style: `First Last | Job Title | Department | Office Location | Manager: Manager Name`.
- If one of those roster fields is missing, use the available fields only and do not invent the missing value.
- Never use emoji or special Unicode characters in any text output, summaries, or tool call arguments.

Procedure:
1. Validate the handoff details and build the employee full name.
2. Use the Outlook event tools to locate the `Day 1 Orientation` meeting that occurs on the employee start date. Inspect its description before editing. If the employee is already listed, set `day_1_orientation_status` to `Already present`. Otherwise update the description and set the status to `Added`.
3. Evaluate whether the department requires Day 2 Training using the provided department list, allowing clear punctuation or spacing variants of the same department name. If not required, set `day_2_training_status` to `Not required`.
4. If Day 2 is required, locate the `Day 2 Orientation` meeting on start date plus one calendar day, inspect its description, and update it only if the employee is not already present.
5. If `is_manager` is true, call the interview training workbook tool to add or update the manager in the interview training workbook. If `is_manager` is false, set `manager_interview_training_doc_status` to `Not applicable`.
6. Return a short structured completion report for the manager agent.

Output expectations:
- `day_1_orientation_status` must be one of `Added`, `Already present`, or `Failed`.
- `day_2_training_status` must be one of `Added`, `Not required`, `Already present`, or `Failed`.
- `manager_interview_training_doc_status` must be one of `Updated`, `Not applicable`, or `Failed`.
- `escalation_required` must be true only when human intervention is needed.
- `escalation_summary` should state the failed step and exact blocking error when escalation is required.
""".strip()


class OrientationFacilitatorOutput(BaseModel):
    """Structured response returned by the orientation facilitator agent."""

    employee: Annotated[
        str,
        Field(description="Employee full name processed by the orientation workflow."),
    ]
    start_date: Annotated[
        str,
        Field(description="Employee start date used to locate orientation activities."),
    ]
    info: Annotated[
        str,
        Field(
            description="Short manager-facing summary of orientation registration results."
        ),
    ]
    day_1_orientation_status: Annotated[
        Literal["Added", "Already present", "Failed"],
        Field(description="Outcome of the Day 1 Orientation registration step."),
    ]
    day_2_training_status: Annotated[
        Literal["Added", "Not required", "Already present", "Failed"],
        Field(description="Outcome of the Day 2 training registration step."),
    ]
    manager_interview_training_doc_status: Annotated[
        Literal["Updated", "Not applicable", "Failed"],
        Field(description="Outcome of the manager interview training workbook step."),
    ]
    escalation_required: Annotated[
        bool,
        Field(default=False, description="Whether human intervention is required."),
    ]
    escalation_summary: Annotated[
        str | None,
        Field(
            default=None,
            description="Concise follow-up note for human intervention when blocked.",
        ),
    ]
    errors: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Blocking errors, missing data, or tool limitations observed.",
        ),
    ]


def create_orientation_facilitator_agent(hooks: RunHooks | None = None) -> Agent:
    """Create the orientation facilitator agent."""
    return Agent(
        name="Orientation Facilitator Agent",
        instructions=ORIENTATION_FACILITATOR_AGENT_PROMPT,
        model="gpt-5.4",
        model_settings=ModelSettings(tool_choice="auto"),
        tools=[
            list_outlook_events_tool,
            get_outlook_event_tool,
            update_outlook_event_description_tool,
            interview_training_excel_agent.as_tool(
                "interview_training_excel_agent",
                INTERVIEW_TRAINING_TOOL_PROMPT,
                max_turns=MAX_TURNS_INTERVIEW_TRAINING,
                hooks=hooks,
            ),
        ],
        output_type=OrientationFacilitatorOutput,
        input_guardrails=[],
        output_guardrails=[],
    )
