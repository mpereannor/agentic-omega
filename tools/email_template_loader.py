from pathlib import Path
from typing import Annotated, Literal

from agents import function_tool
from pydantic import Field

ROOT_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT_DIR / "data" / "email_templates"
TemplateName = Literal[
    "employee_acknowledgement",
    "manager_acknowledgement",
    "welcome_email",
    "announcement_permission",
    "provisioning_guidance_update",
    "operational_role_notification",
    "background_check_completion",
    "department_new_hire_announcement",
    "interview_notes_completion",
    "offer_acceptance_confirmation",
    "reference_check_completion",
    "servicenow_ticket_creation",
    "start_date_confirmation",
]

TEMPLATE_PATHS = {
    "employee_acknowledgement": TEMPLATE_DIR / "employee_acknowledgement.md",
    "manager_acknowledgement": TEMPLATE_DIR / "manager_acknowledgement.md",
    "welcome_email": TEMPLATE_DIR / "welcome_email.md",
    "announcement_permission": TEMPLATE_DIR / "announcement_permission.md",
    "provisioning_guidance_update": (
        TEMPLATE_DIR / "provisioning_guidance_update.md"
    ),
    "operational_role_notification": (
        TEMPLATE_DIR / "operational_role_notification.md"
    ),
    "background_check_completion": TEMPLATE_DIR / "background_check_completion.md",
    "department_new_hire_announcement": (
        TEMPLATE_DIR / "department_new_hire_announcement.md"
    ),
    "interview_notes_completion": TEMPLATE_DIR / "interview_notes_completion.md",
    "offer_acceptance_confirmation": (
        TEMPLATE_DIR / "offer_acceptance_confirmation.md"
    ),
    "reference_check_completion": TEMPLATE_DIR / "reference_check_completion.md",
    "servicenow_ticket_creation": TEMPLATE_DIR / "servicenow_ticket_creation.md",
    "start_date_confirmation": TEMPLATE_DIR / "start_date_confirmation.md",
}


@function_tool
def email_template_loader_tool(
    template_name: Annotated[
        TemplateName,
        Field(description="Supported email template identifier."),
    ],
) -> str:
    """Load a supported email template as markdown text.

    Supported templates:
    - `employee_acknowledgement`: Signed-offer receipt email to the employee.
      Use after offer acceptance when sending the candidate-facing acknowledgement.
    - `manager_acknowledgement`: Signed-offer receipt email to the hiring manager.
      Use after offer acceptance when sending the manager-facing next-steps summary.
    - `welcome_email`: Welcome email to the employee after move-to-hire and orientation setup.
      Use when the hire is ready for first-day onboarding communication.
    - `announcement_permission`: Approval-style update to the hiring manager.
      Use when all prerequisites are complete and the manager may announce the hire.
    - `provisioning_guidance_update`: IT onboarding follow-up to the hiring manager.
      Use after ServiceNow provisioning guidance has been added or confirmed on the ticket.
    - `operational_role_notification`: Operational notice for Admin, EA, or HRT hires.
      Use when Chelsea Gagne and Dawn Towns need the new-hire summary for these roles.
    - `background_check_completion`: HR technician update to hiring manager and recruiter.
      Use when background checks are complete and hiring can move to the next steps.
    - `department_new_hire_announcement`: Team announcement from the hiring manager.
      Use when the department is ready to be notified about the new hire.
    - `interview_notes_completion`: Simple interview-notes handoff email.
      Use when the hiring manager sends interview notes to recruiter and HR technician.
    - `offer_acceptance_confirmation`: Operational offer-acceptance update to stakeholders.
      Use when HR confirms the signed offer to the hiring manager, recruiter, and HR advisor.
    - `reference_check_completion`: Hiring manager confirmation that references are done.
      Use when final reference checks are complete and the process can proceed.
    - `servicenow_ticket_creation`: Service Desk ticket notification email format.
      Use when a new onboarding or arrival ServiceNow ticket is created.
    - `start_date_confirmation`: Hiring manager confirmation of the agreed start date.
      Use when the candidate has confirmed the effective start date.

    Args:
        template_name: Literal identifier for the template to load.

    Returns:
        Markdown content for the requested template.
    """
    return TEMPLATE_PATHS[template_name].read_text(encoding="utf-8").strip()
