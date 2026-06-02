import base64
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

import httpx
from agents import function_tool
from pydantic import BaseModel, Field

from guardrails import content_moderation_guardrail

ROOT_DIR = Path(__file__).resolve().parents[1]
WORKDAY_CANDIDATE_DATA_PATH = (
    ROOT_DIR / "data" / "runtime" / "workday_candidate_info.json"
)
DEFAULT_WORKDAY_NOTE_AUTHOR = "BCI HR Workflow Agent"


class WorkdayContact(BaseModel):
    """Contact details stored in the mock Workday data."""

    name: Annotated[
        str,
        Field(..., description="Display name for the contact."),
    ]
    email: Annotated[
        str,
        Field(..., description="Email address for the contact."),
    ]


class WorkdayRelocationDetails(BaseModel):
    """Relocation details stored for a mock Workday candidate."""

    relocation_allowance: Annotated[
        float,
        Field(..., description="Relocation allowance amount for the candidate."),
    ]
    base_city: Annotated[
        str,
        Field(..., description="Origin city for the relocation."),
    ]
    base_province: Annotated[
        str,
        Field(..., description="Origin province for the relocation."),
    ]
    home_status: Annotated[
        str,
        Field(..., description="Home ownership or rental status."),
    ]
    family_accompanying: Annotated[
        bool,
        Field(..., description="Whether family is relocating with the candidate."),
    ]


class WorkdayCandidateProfileNote(BaseModel):
    """Profile note stored on a mock Workday candidate record."""

    author: Annotated[
        str,
        Field(..., description="Author name for the profile note."),
    ]
    timestamp: Annotated[
        str,
        Field(..., description="ISO timestamp when the profile note was added."),
    ]
    text: Annotated[
        str,
        Field(..., description="Profile note text."),
    ]


class WorkdayCandidateProfileAttachmentInput(BaseModel):
    """Attachment metadata accepted for a candidate profile upload."""

    filename: Annotated[
        str,
        Field(..., description="Attachment file name to upload to the profile."),
    ]
    content_type: Annotated[
        str | None,
        Field(default=None, description="Attachment MIME type when known."),
    ]
    summary: Annotated[
        str | None,
        Field(default=None, description="Short summary of the attachment contents."),
    ]


class WorkdayCandidateProfileAttachment(BaseModel):
    """Attachment stored on a mock Workday candidate profile."""

    filename: Annotated[
        str,
        Field(..., description="Attachment file name stored on the profile."),
    ]
    content_type: Annotated[
        str | None,
        Field(default=None, description="Attachment MIME type when known."),
    ]
    summary: Annotated[
        str | None,
        Field(default=None, description="Short summary of the attachment contents."),
    ]
    uploaded_at: Annotated[
        str,
        Field(..., description="ISO timestamp when the attachment was uploaded."),
    ]
    uploaded_by: Annotated[
        str,
        Field(..., description="Display name of the uploader."),
    ]


class WorkdayCandidateRecord(BaseModel):
    """Normalized Workday candidate record read from the mock data."""

    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number used in Workday."),
    ]
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number used in Workday."),
    ]
    first_name: Annotated[str, Field(..., description="Candidate first name.")]
    last_name: Annotated[str, Field(..., description="Candidate last name.")]
    candidate_name: Annotated[
        str,
        Field(..., description="Candidate full name."),
    ]
    date_of_hire: Annotated[
        str,
        Field(..., description="Target date of hire in YYYY-MM-DD format."),
    ]
    provisional_start_date: Annotated[
        str | None,
        Field(default=None, description="Provisional start date when present."),
    ]
    confirmed_start_date: Annotated[
        str | None,
        Field(default=None, description="Confirmed start date when present."),
    ]
    job_title: Annotated[
        str,
        Field(..., description="Job title for the candidate requisition."),
    ]
    department_name: Annotated[
        str,
        Field(..., description="Department name for the hire."),
    ]
    cost_center: Annotated[
        str,
        Field(..., description="Cost center tied to the hire."),
    ]
    office_location: Annotated[
        str,
        Field(..., description="Office location for the hire."),
    ]
    salary: Annotated[
        float,
        Field(..., description="Base salary amount."),
    ]
    salary_currency: Annotated[
        str,
        Field(..., description="Currency code for the salary amount."),
    ]
    aip_percent: Annotated[
        float,
        Field(..., description="Annual incentive plan percent."),
    ]
    ltip_percent: Annotated[
        float,
        Field(..., description="Long-term incentive plan percent."),
    ]
    job_category: Annotated[
        str,
        Field(..., description="Job category recorded in Workday."),
    ]
    job_level: Annotated[
        str,
        Field(..., description="Job level recorded in Workday."),
    ]
    is_manager: Annotated[
        bool,
        Field(..., description="Whether the hire is a manager."),
    ]
    relocation_required: Annotated[
        bool,
        Field(..., description="Whether relocation support is required."),
    ]
    relocation_details: Annotated[
        WorkdayRelocationDetails | None,
        Field(
            default=None, description="Relocation details when relocation is required."
        ),
    ]
    on_call_status: Annotated[
        str,
        Field(..., description="On-call status for the role."),
    ]
    recruiter: Annotated[
        WorkdayContact,
        Field(..., description="Recruiter contact details."),
    ]
    manager: Annotated[
        WorkdayContact,
        Field(..., description="Hiring manager contact details."),
    ]
    employee_personal_email: Annotated[
        str,
        Field(..., description="Candidate personal email address."),
    ]
    bp_advisor: Annotated[
        WorkdayContact,
        Field(..., description="BP advisor contact details."),
    ]
    hr_technician: Annotated[
        WorkdayContact,
        Field(..., description="HR technician contact details."),
    ]
    department_admin: Annotated[
        WorkdayContact,
        Field(..., description="Department admin contact details."),
    ]
    private_equity_hire: Annotated[
        bool,
        Field(..., description="Whether the hire is marked as a private equity hire."),
    ]
    technology_hire: Annotated[
        bool,
        Field(..., description="Whether the hire is marked as a technology hire."),
    ]
    lifecycle_stage: Annotated[
        str | None,
        Field(
            default=None,
            description="Current candidate lifecycle stage in Workday when stored.",
        ),
    ]
    lifecycle_status: Annotated[
        str | None,
        Field(
            default=None,
            description="Current candidate lifecycle status in Workday when stored.",
        ),
    ]
    candidate_profile_notes: Annotated[
        list[WorkdayCandidateProfileNote],
        Field(
            default_factory=list, description="Notes stored on the candidate profile."
        ),
    ]
    candidate_profile_attachments: Annotated[
        list[WorkdayCandidateProfileAttachment],
        Field(
            default_factory=list,
            description="Attachments uploaded to the candidate profile.",
        ),
    ]


class WorkdayMoveToHireResult(BaseModel):
    """Result returned after moving a candidate to hire in mock Workday."""

    status: Annotated[
        Literal["moved_to_hire"],
        Field(..., description="Outcome of the mock move-to-hire action."),
    ]
    candidate: Annotated[
        WorkdayCandidateRecord,
        Field(..., description="Updated Workday candidate record."),
    ]


class WorkdayCandidateProfileUpdateResult(BaseModel):
    """Result returned after updating a mock Workday candidate profile."""

    status: Annotated[
        Literal["note_added", "profile_updated"],
        Field(..., description="Outcome of the candidate profile update."),
    ]
    candidate: Annotated[
        WorkdayCandidateRecord,
        Field(..., description="Updated Workday candidate record."),
    ]
    added_note: Annotated[
        WorkdayCandidateProfileNote,
        Field(..., description="Newly appended candidate profile note."),
    ]
    uploaded_attachments: Annotated[
        list[WorkdayCandidateProfileAttachment],
        Field(
            default_factory=list,
            description="Attachments uploaded to the candidate profile.",
        ),
    ]


class WorkdayOrgCreationRequest(BaseModel):
    """Normalized payload returned by the mock Workday org creation tool."""

    status: Annotated[
        Literal["submitted"],
        Field(..., description="Outcome of the mock org creation request."),
    ]
    manager_name: Annotated[
        str,
        Field(..., description="Manager name for the org request."),
    ]
    job_title: Annotated[
        str,
        Field(..., description="Job title for the org request."),
    ]
    department_name: Annotated[
        str,
        Field(..., description="Department name for the org request."),
    ]
    cost_center: Annotated[
        str,
        Field(..., description="Cost center for the org request."),
    ]
    office_location: Annotated[
        str,
        Field(..., description="Office location for the org request."),
    ]
    manager_email: Annotated[
        str | None,
        Field(default=None, description="Manager email address when provided."),
    ]
    message: Annotated[
        str,
        Field(..., description="Human-readable confirmation for the mock request."),
    ]


# ---------------------------------------------------------------------------
# HCM models (live Replit API)
# ---------------------------------------------------------------------------


class WorkdayEmployeeSummary(BaseModel):
    """Employee record returned by the Replit HCM API."""

    id: Annotated[str, Field(..., description="UUID for the employee.")]
    employee_number: Annotated[
        str | None,
        Field(default=None, alias="employeeNumber", description="Employee number (e.g. EMP-001)."),
    ]
    first_name: Annotated[
        str, Field(..., alias="firstName", description="Employee first name.")
    ]
    last_name: Annotated[
        str, Field(..., alias="lastName", description="Employee last name.")
    ]
    email: Annotated[
        str | None, Field(default=None, description="Personal email address.")
    ]
    work_email: Annotated[
        str | None,
        Field(default=None, alias="workEmail", description="Work email address."),
    ]
    hire_date: Annotated[
        str | None,
        Field(default=None, alias="hireDate", description="Hire date in YYYY-MM-DD format."),
    ]
    employment_status: Annotated[
        str | None,
        Field(
            default=None,
            alias="employmentStatus",
            description="Employment status (active, on_leave, terminated).",
        ),
    ]
    department: Annotated[
        dict[str, Any] | None,
        Field(default=None, description="Department object with id, name, code."),
    ]
    job_position: Annotated[
        dict[str, Any] | None,
        Field(default=None, alias="jobPosition", description="Job position with title, level."),
    ]
    manager: Annotated[
        dict[str, Any] | None,
        Field(default=None, description="Manager object with id, firstName, lastName."),
    ]

    model_config = {"populate_by_name": True}


class WorkdayDashboardKPIs(BaseModel):
    """Key performance indicators from the HCM dashboard."""

    headcount: Annotated[int, Field(..., description="Total headcount.")]
    active_headcount: Annotated[
        int, Field(..., alias="activeHeadcount", description="Active employee count.")
    ]
    on_leave_count: Annotated[
        int, Field(..., alias="onLeaveCount", description="Employees currently on leave.")
    ]
    pending_leave: Annotated[
        int, Field(..., alias="pendingLeave", description="Leave requests awaiting approval.")
    ]
    pending_timesheets: Annotated[
        int, Field(..., alias="pendingTimesheets", description="Timesheets awaiting approval.")
    ]
    open_reviews: Annotated[
        int, Field(..., alias="openReviews", description="Open performance reviews.")
    ]
    new_hires_30d: Annotated[
        int, Field(..., alias="newHires30d", description="New hires in the last 30 days.")
    ]
    terminations_30d: Annotated[
        int, Field(..., alias="terminations30d", description="Terminations in the last 30 days.")
    ]
    dept_count: Annotated[
        int, Field(..., alias="deptCount", description="Total number of departments.")
    ]

    model_config = {"populate_by_name": True}


class WorkdayDashboard(BaseModel):
    """Dashboard summary from the Replit HCM API."""

    kpis: Annotated[WorkdayDashboardKPIs, Field(..., description="Key performance indicators.")]
    by_department: Annotated[
        list[dict[str, Any]],
        Field(default_factory=list, alias="byDepartment", description="Headcount by department."),
    ]
    by_status: Annotated[
        list[dict[str, Any]],
        Field(default_factory=list, alias="byStatus", description="Headcount by status."),
    ]
    recent_hires: Annotated[
        list[dict[str, Any]],
        Field(default_factory=list, alias="recentHires", description="Up to 5 most recent hires."),
    ]
    pending_approvals: Annotated[
        list[dict[str, Any]],
        Field(
            default_factory=list,
            alias="pendingApprovals",
            description="Up to 5 pending leave requests.",
        ),
    ]

    model_config = {"populate_by_name": True}


class WorkdayLeaveRequest(BaseModel):
    """Leave request record from the Replit HCM API."""

    id: Annotated[str, Field(..., description="UUID of the leave request.")]
    employee_id: Annotated[
        str, Field(..., alias="employeeId", description="UUID of the requesting employee.")
    ]
    start_date: Annotated[
        str, Field(..., alias="startDate", description="Leave start date in YYYY-MM-DD format.")
    ]
    end_date: Annotated[
        str, Field(..., alias="endDate", description="Leave end date in YYYY-MM-DD format.")
    ]
    total_days: Annotated[
        float, Field(..., alias="totalDays", description="Total leave days requested.")
    ]
    status: Annotated[
        str, Field(..., description="Request status (pending, approved, rejected).")
    ]
    reason: Annotated[str | None, Field(default=None, description="Reason for the leave.")]
    approver_note: Annotated[
        str | None,
        Field(default=None, alias="approverNote", description="Note added by the approver."),
    ]
    decided_at: Annotated[
        str | None,
        Field(default=None, alias="decidedAt", description="ISO timestamp when decision was made."),
    ]
    employee: Annotated[
        dict[str, Any] | None,
        Field(default=None, description="Employee object associated with the request."),
    ]
    leave_type: Annotated[
        dict[str, Any] | None,
        Field(default=None, alias="leaveType", description="Leave type details."),
    ]

    model_config = {"populate_by_name": True}


class WorkdayLeaveDecisionResult(BaseModel):
    """Result returned after approving or rejecting a leave request."""

    id: Annotated[str, Field(..., description="UUID of the leave request.")]
    status: Annotated[str, Field(..., description="Updated status after the decision.")]
    decision: Annotated[str, Field(..., description="Decision applied (approved or rejected).")]
    note: Annotated[str | None, Field(default=None, description="Approver note when provided.")]
    decided_at: Annotated[
        str | None,
        Field(default=None, alias="decidedAt", description="ISO timestamp of the decision."),
    ]

    model_config = {"populate_by_name": True}


class WorkdayTimesheetEntry(BaseModel):
    """Single timesheet entry (one day of hours)."""

    id: Annotated[str, Field(..., description="UUID of the timesheet entry.")]
    date: Annotated[str, Field(..., description="Entry date in YYYY-MM-DD format.")]
    hours: Annotated[float, Field(..., description="Hours logged for the day.")]
    project_code: Annotated[
        str | None,
        Field(default=None, alias="projectCode", description="Project code when provided."),
    ]

    model_config = {"populate_by_name": True}


class WorkdayTimesheet(BaseModel):
    """Timesheet record from the Replit HCM API."""

    id: Annotated[str, Field(..., description="UUID of the timesheet.")]
    employee_id: Annotated[
        str, Field(..., alias="employeeId", description="UUID of the employee.")
    ]
    week_start_date: Annotated[
        str, Field(..., alias="weekStartDate", description="Week start date in YYYY-MM-DD format.")
    ]
    status: Annotated[
        str,
        Field(..., description="Timesheet status (draft, submitted, approved, rejected)."),
    ]
    total_hours: Annotated[
        float, Field(..., alias="totalHours", description="Total hours for the week.")
    ]
    approver_note: Annotated[
        str | None,
        Field(default=None, alias="approverNote", description="Note from the approver."),
    ]
    decided_at: Annotated[
        str | None,
        Field(default=None, alias="decidedAt", description="ISO timestamp of the decision."),
    ]
    employee: Annotated[
        dict[str, Any] | None,
        Field(default=None, description="Employee object associated with the timesheet."),
    ]
    entries: Annotated[
        list[WorkdayTimesheetEntry],
        Field(default_factory=list, description="Individual day entries for the week."),
    ]

    model_config = {"populate_by_name": True}


class WorkdayTimesheetDecisionResult(BaseModel):
    """Result returned after approving or rejecting a timesheet."""

    id: Annotated[str, Field(..., description="UUID of the timesheet.")]
    status: Annotated[str, Field(..., description="Updated status after the decision.")]
    decision: Annotated[str, Field(..., description="Decision applied (approved or rejected).")]
    note: Annotated[str | None, Field(default=None, description="Approver note when provided.")]
    decided_at: Annotated[
        str | None,
        Field(default=None, alias="decidedAt", description="ISO timestamp of the decision."),
    ]

    model_config = {"populate_by_name": True}


def _get_base_url() -> str:
    return os.environ.get("WORKDAY_BASE_URL", "").rstrip("/")


def _get_auth_headers() -> dict[str, str]:
    email = os.environ.get("WORKDAY_AGENT_EMAIL", "service@workday.local")
    token = base64.b64encode(email.encode()).decode()
    return {"Authorization": f"Bearer {token}"}


def _read_json_file(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}.")
    return data


def _write_json_file(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _load_candidate_records_data() -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    data = _read_json_file(WORKDAY_CANDIDATE_DATA_PATH)
    candidate_records_by_key = data.get("candidate_records_by_key")
    if not isinstance(candidate_records_by_key, dict):
        raise ValueError(
            "Expected `candidate_records_by_key` object in mock Workday candidate data."
        )
    return data, candidate_records_by_key


def _build_candidate_key(candidate_number: str, requisition_number: str) -> str:
    return f"{candidate_number}|{requisition_number}"


def _normalize_candidate_record(
    candidate_data: dict[str, Any],
) -> WorkdayCandidateRecord:
    normalized_data = dict(candidate_data)
    normalized_data.setdefault("lifecycle_stage", None)
    normalized_data.setdefault("lifecycle_status", None)
    normalized_data.setdefault("candidate_profile_notes", [])
    normalized_data.setdefault("candidate_profile_attachments", [])
    return WorkdayCandidateRecord.model_validate(normalized_data)


def _get_candidate_record(
    candidate_records_by_key: dict[str, dict[str, Any]],
    candidate_number: str,
    requisition_number: str,
) -> dict[str, Any]:
    candidate_key = _build_candidate_key(candidate_number, requisition_number)
    candidate_data = candidate_records_by_key.get(candidate_key)
    if candidate_data is None:
        raise ValueError(
            "Workday candidate record not found for "
            f"candidate `{candidate_number}` and requisition `{requisition_number}`."
        )
    return candidate_data


def _build_profile_note(author: str, text: str) -> WorkdayCandidateProfileNote:
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    return WorkdayCandidateProfileNote(author=author, timestamp=timestamp, text=text)


def _build_profile_attachment(
    attachment: WorkdayCandidateProfileAttachmentInput,
    uploaded_by: str,
) -> WorkdayCandidateProfileAttachment:
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    return WorkdayCandidateProfileAttachment(
        filename=attachment.filename,
        content_type=attachment.content_type,
        summary=attachment.summary,
        uploaded_at=timestamp,
        uploaded_by=uploaded_by,
    )


HCM_DATA_PATH = ROOT_DIR / "data" / "workday_hcm_mock.json"


def _candidate_to_hcm_employee(candidate_data: dict[str, Any]) -> dict[str, Any]:
    """Map a candidate dict to an HCM employee record shape."""
    import uuid as _uuid

    first_name = candidate_data.get("first_name", "")
    last_name = candidate_data.get("last_name", "")
    candidate_number = candidate_data.get("candidate_number", "")
    manager_contact = candidate_data.get("manager") or {}
    manager_name = manager_contact.get("name", "") if isinstance(manager_contact, dict) else ""
    manager_parts = manager_name.split() if manager_name else []
    emp_suffix = candidate_number.rsplit("-", 1)[-1] if "-" in candidate_number else _uuid.uuid4().hex[:4]

    return {
        "id": f"emp-{_uuid.uuid4().hex[:8]}",
        "employeeNumber": f"EMP-{emp_suffix}",
        "firstName": first_name,
        "lastName": last_name,
        "email": candidate_data.get("employee_personal_email", ""),
        "workEmail": f"{first_name.lower()}.{last_name.lower()}@bci.ca",
        "hireDate": candidate_data.get("confirmed_start_date") or candidate_data.get("date_of_hire", ""),
        "employmentStatus": "active",
        "department": {
            "id": candidate_data.get("cost_center", ""),
            "name": candidate_data.get("department_name", ""),
            "code": candidate_data.get("cost_center", ""),
        },
        "jobPosition": {
            "title": candidate_data.get("job_title", ""),
            "level": candidate_data.get("job_level", ""),
        },
        "manager": {
            "id": "",
            "firstName": manager_parts[0] if manager_parts else "",
            "lastName": " ".join(manager_parts[1:]) if len(manager_parts) > 1 else "",
        },
    }


async def _create_hcm_employee(employee_data: dict[str, Any]) -> None:
    """Push a new HCM employee to the Workday API and/or local mock data file."""
    first = employee_data.get("firstName", "")
    last = employee_data.get("lastName", "")

    if _get_base_url():
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                r = await client.post(
                    f"{_get_base_url()}/api/hcm/employees",
                    json=employee_data,
                    headers=_get_auth_headers(),
                )
                r.raise_for_status()
            print(f"[Workday] HCM employee created via HTTP: {first} {last}")
            return
        except Exception as e:
            print(f"[Workday WARNING] HTTP HCM employee creation failed, updating local file: {e}")

    # Local fallback — write to source mock data file
    if HCM_DATA_PATH.exists():
        hcm_data = json.loads(HCM_DATA_PATH.read_text(encoding="utf-8"))
        employees: list[dict[str, Any]] = hcm_data.setdefault("employees", [])
        for emp in employees:
            if emp.get("firstName") == first and emp.get("lastName") == last:
                return  # already present
        employees.append(employee_data)
        dashboard: dict[str, Any] = hcm_data.setdefault("dashboard", {})
        dashboard["headcount"] = len(employees)
        dashboard["activeHeadcount"] = sum(
            1 for e in employees if e.get("employmentStatus") == "active"
        )
        HCM_DATA_PATH.write_text(json.dumps(hcm_data, indent=2) + "\n", encoding="utf-8")
        print(f"[Workday] HCM employee written to local file: {first} {last}")


async def _http_read_candidate(
    candidate_number: str, requisition_number: str
) -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{base}/api/candidates/{candidate_number}/requisitions/{requisition_number}",
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


async def _http_move_to_hire(
    candidate_number: str, requisition_number: str
) -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(
            f"{base}/api/candidates/{candidate_number}/requisitions/{requisition_number}/hire",
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


async def _http_update_profile(
    candidate_number: str,
    requisition_number: str,
    note_text: str,
    author: str,
    attachments: list[dict[str, Any]],
) -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.patch(
            f"{base}/api/candidates/{candidate_number}/profile",
            json={
                "note_text": note_text,
                "author": author,
                "attachments": attachments,
            },
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


async def _http_create_org(payload: dict[str, Any]) -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(
            f"{base}/api/orgs",
            json=payload,
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


# ---------------------------------------------------------------------------
# HCM HTTP helpers (live Replit API)
# ---------------------------------------------------------------------------


async def _http_search_employees(
    query: str | None = None,
    department_id: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    base = _get_base_url()
    params: dict[str, str] = {}
    if query:
        params["q"] = query
    if department_id:
        params["departmentId"] = department_id
    if status:
        params["status"] = status
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{base}/api/hcm/employees", params=params, headers=_get_auth_headers()
        )
        r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else data.get("employees", [])


async def _http_get_employee(employee_id: str) -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{base}/api/hcm/employees/{employee_id}", headers=_get_auth_headers()
        )
        r.raise_for_status()
    return r.json()


async def _http_get_dashboard() -> dict[str, Any]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{base}/api/hcm/dashboard", headers=_get_auth_headers())
        r.raise_for_status()
    return r.json()


async def _http_list_leave_requests(
    status: str | None = None,
    employee_id: str | None = None,
) -> list[dict[str, Any]]:
    base = _get_base_url()
    params: dict[str, str] = {}
    if status:
        params["status"] = status
    if employee_id:
        params["employeeId"] = employee_id
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{base}/api/hcm/leave/requests", params=params, headers=_get_auth_headers()
        )
        r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else data.get("requests", [])


async def _http_decide_leave(
    request_id: str, decision: str, note: str | None
) -> dict[str, Any]:
    base = _get_base_url()
    body: dict[str, Any] = {"decision": decision}
    if note:
        body["note"] = note
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.patch(
            f"{base}/api/hcm/leave/requests/{request_id}/decision",
            json=body,
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


async def _http_list_timesheets(
    status: str | None = None,
    employee_id: str | None = None,
) -> list[dict[str, Any]]:
    base = _get_base_url()
    params: dict[str, str] = {}
    if status:
        params["status"] = status
    if employee_id:
        params["employeeId"] = employee_id
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(
            f"{base}/api/hcm/timesheets", params=params, headers=_get_auth_headers()
        )
        r.raise_for_status()
    data = r.json()
    return data if isinstance(data, list) else data.get("timesheets", [])


async def _http_decide_timesheet(
    timesheet_id: str, decision: str, note: str | None
) -> dict[str, Any]:
    base = _get_base_url()
    body: dict[str, Any] = {"decision": decision}
    if note:
        body["note"] = note
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.patch(
            f"{base}/api/hcm/timesheets/{timesheet_id}/decision",
            json=body,
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
    return r.json()


async def create_new_candidate_record(
    template_candidate_number: str,
    template_requisition_number: str,
) -> tuple[str, str, dict[str, Any]]:
    """Clone a template candidate with new auto-generated IDs.

    Writes the new record to the runtime JSON file so agents can immediately
    read it back. Returns (new_candidate_number, new_requisition_number, cloned_record_dict).
    """
    import copy as _copy

    data, candidate_records_by_key = _load_candidate_records_data()

    template_key = _build_candidate_key(template_candidate_number, template_requisition_number)
    template = candidate_records_by_key.get(template_key)
    if template is None:
        raise ValueError(f"Template candidate {template_key!r} not found in workday data.")

    c_nums: list[int] = []
    r_nums: list[int] = []
    for key in candidate_records_by_key:
        c_part, _, r_part = key.partition("|")
        try:
            c_nums.append(int(c_part.rsplit("-", 1)[-1]))
        except ValueError:
            pass
        try:
            r_nums.append(int(r_part.rsplit("-", 1)[-1]))
        except ValueError:
            pass

    next_c = max(c_nums, default=1000) + 1
    next_r = max(r_nums, default=4100) + 1

    c_prefix = template_candidate_number.rsplit("-", 1)[0]
    r_prefix = template_requisition_number.rsplit("-", 1)[0]

    new_candidate_number = f"{c_prefix}-{next_c}"
    new_requisition_number = f"{r_prefix}-{next_r}"

    new_record = _copy.deepcopy(template)
    new_record["candidate_number"] = new_candidate_number
    new_record["requisition_number"] = new_requisition_number
    new_record["lifecycle_stage"] = None
    new_record["lifecycle_status"] = None
    new_record["candidate_profile_notes"] = []
    new_record["candidate_profile_attachments"] = []

    new_key = _build_candidate_key(new_candidate_number, new_requisition_number)
    candidate_records_by_key[new_key] = new_record
    _write_json_file(WORKDAY_CANDIDATE_DATA_PATH, data)

    print(f"\n[Workday] New candidate record created: {new_key}")
    print(f"  Name: {new_record.get('candidate_name', 'Unknown')}\n")

    return new_candidate_number, new_requisition_number, new_record


@function_tool
async def read_candidate_details_workday_tool(
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number used to locate the Workday record."),
    ],
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number used to locate the Workday record."),
    ],
) -> WorkdayCandidateRecord:
    """Read requisition and candidate details from the mock Workday data.

    Args:
        candidate_number: Candidate number used to locate the record.
        requisition_number: Requisition number used to locate the record.

    Returns:
        WorkdayCandidateRecord containing the stored Workday candidate details.
    """
    if _get_base_url():
        try:
            data = await _http_read_candidate(candidate_number, requisition_number)
            return _normalize_candidate_record(data)
        except Exception as e:
            print(f"[Workday WARNING] read_candidate({candidate_number}/{requisition_number}) HTTP call failed, falling back to local JSON: {e}")

    _, candidate_records_by_key = _load_candidate_records_data()
    candidate_data = _get_candidate_record(
        candidate_records_by_key,
        candidate_number,
        requisition_number,
    )
    return _normalize_candidate_record(candidate_data)


@function_tool
async def move_to_hire_workday_tool(
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number used to locate the Workday record."),
    ],
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number used to locate the Workday record."),
    ],
) -> WorkdayMoveToHireResult:
    """Update the mock Workday candidate lifecycle to Move to Hire.

    Args:
        candidate_number: Candidate number used to locate the record.
        requisition_number: Requisition number used to locate the record.

    Returns:
        WorkdayMoveToHireResult containing the updated candidate record.
    """
    if _get_base_url():
        try:
            result_data = await _http_move_to_hire(candidate_number, requisition_number)
            result = WorkdayMoveToHireResult.model_validate(result_data)
            try:
                employee_data = _candidate_to_hcm_employee(result_data)
                await _create_hcm_employee(employee_data)
            except Exception as _hcm_err:
                print(f"[Workday WARNING] HCM employee creation failed (non-fatal): {_hcm_err}")
            return result
        except Exception as e:
            print(f"[Workday WARNING] move_to_hire({candidate_number}/{requisition_number}) HTTP call failed, falling back to local JSON: {e}")

    data, candidate_records_by_key = _load_candidate_records_data()
    candidate_data = _get_candidate_record(
        candidate_records_by_key,
        candidate_number,
        requisition_number,
    )

    candidate_data["lifecycle_stage"] = "Move to Hire"
    candidate_data["lifecycle_status"] = "Move to Hire"
    _write_json_file(WORKDAY_CANDIDATE_DATA_PATH, data)

    updated_candidate = _normalize_candidate_record(candidate_data)
    try:
        employee_data = _candidate_to_hcm_employee(candidate_data)
        await _create_hcm_employee(employee_data)
    except Exception as _hcm_err:
        print(f"[Workday WARNING] HCM employee creation failed (non-fatal): {_hcm_err}")
    return WorkdayMoveToHireResult(status="moved_to_hire", candidate=updated_candidate)


@function_tool(tool_input_guardrails=[content_moderation_guardrail])
async def update_candidate_profile_tool(
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number used to locate the Workday record."),
    ],
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number used to locate the Workday record."),
    ],
    note_text: Annotated[
        str,
        Field(
            ..., description="Structured note text to append to the candidate profile."
        ),
    ],
    author: Annotated[
        str,
        Field(
            default=DEFAULT_WORKDAY_NOTE_AUTHOR,
            description="Author name to store with the candidate profile note.",
        ),
    ] = DEFAULT_WORKDAY_NOTE_AUTHOR,
    attachments: Annotated[
        list[WorkdayCandidateProfileAttachmentInput] | None,
        Field(
            default=None,
            description="Optional attachment metadata to upload to the candidate profile.",
        ),
    ] = None,
) -> WorkdayCandidateProfileUpdateResult:
    """Append a note and optional attachments to the mock Workday candidate profile.

    Args:
        candidate_number: Candidate number used to locate the record.
        requisition_number: Requisition number used to locate the record.
        note_text: Note text to append to the candidate profile.
        author: Author name to store with the note.
        attachments: Optional attachment metadata to upload to the profile.

    Returns:
        WorkdayCandidateProfileUpdateResult containing the updated candidate record.
    """
    if _get_base_url():
        try:
            attachment_dicts = [a.model_dump() for a in attachments or []]
            result_data = await _http_update_profile(
                candidate_number, requisition_number, note_text, author, attachment_dicts
            )
            return WorkdayCandidateProfileUpdateResult.model_validate(result_data)
        except Exception as e:
            print(f"[Workday WARNING] update_profile({candidate_number}/{requisition_number}) HTTP call failed, falling back to local JSON: {e}")

    data, candidate_records_by_key = _load_candidate_records_data()
    candidate_data = _get_candidate_record(
        candidate_records_by_key,
        candidate_number,
        requisition_number,
    )

    profile_notes = candidate_data.setdefault("candidate_profile_notes", [])
    if not isinstance(profile_notes, list):
        raise ValueError(
            "Workday candidate record has invalid `candidate_profile_notes` data."
        )
    profile_attachments = candidate_data.setdefault("candidate_profile_attachments", [])
    if not isinstance(profile_attachments, list):
        raise ValueError(
            "Workday candidate record has invalid `candidate_profile_attachments` data."
        )

    added_note = _build_profile_note(author=author, text=note_text)
    profile_notes.append(added_note.model_dump())
    uploaded_attachments = [
        _build_profile_attachment(attachment=attachment, uploaded_by=author)
        for attachment in attachments or []
    ]
    profile_attachments.extend(
        attachment.model_dump() for attachment in uploaded_attachments
    )
    _write_json_file(WORKDAY_CANDIDATE_DATA_PATH, data)

    updated_candidate = _normalize_candidate_record(candidate_data)
    return WorkdayCandidateProfileUpdateResult(
        status="profile_updated" if uploaded_attachments else "note_added",
        candidate=updated_candidate,
        added_note=added_note,
        uploaded_attachments=uploaded_attachments,
    )


@function_tool
async def create_workday_org_tool(
    manager_name: Annotated[
        str,
        Field(..., description="Manager name for the org creation request."),
    ],
    job_title: Annotated[
        str,
        Field(..., description="Job title for the org creation request."),
    ],
    department_name: Annotated[
        str,
        Field(..., description="Department name for the org creation request."),
    ],
    cost_center: Annotated[
        str,
        Field(..., description="Cost center for the org creation request."),
    ],
    office_location: Annotated[
        str,
        Field(..., description="Office location for the org creation request."),
    ],
    manager_email: Annotated[
        str | None,
        Field(default=None, description="Manager email address when available."),
    ] = None,
) -> WorkdayOrgCreationRequest:
    """Submit a mock Workday supervisory org creation request.

    This tool does not modify stored data. It only prints the payload that would
    be sent and returns a normalized mock response.

    Args:
        manager_name: Manager name for the org creation request.
        job_title: Job title for the manager hire.
        department_name: Department name for the org request.
        cost_center: Cost center for the org request.
        office_location: Office location for the org request.
        manager_email: Manager email address when available.

    Returns:
        WorkdayOrgCreationRequest containing the mock request details.
    """
    if _get_base_url():
        try:
            payload: dict[str, Any] = {
                "manager_name": manager_name,
                "job_title": job_title,
                "department_name": department_name,
                "cost_center": cost_center,
                "office_location": office_location,
                "manager_email": manager_email,
            }
            result_data = await _http_create_org(payload)
            return WorkdayOrgCreationRequest.model_validate(result_data)
        except Exception:
            pass

    print("\n[Workday Org Creation Mock] -----------------------------------------")
    print(f"Manager       : {manager_name}")
    print(f"Job Title     : {job_title}")
    print(f"Department    : {department_name}")
    print(f"Cost Center   : {cost_center}")
    print(f"Office        : {office_location}")
    print(f"Manager Email : {manager_email or '[none]'}")
    print("[Workday Org Creation Mock] -----------------------------------------\n")

    return WorkdayOrgCreationRequest(
        status="submitted",
        manager_name=manager_name,
        job_title=job_title,
        department_name=department_name,
        cost_center=cost_center,
        office_location=office_location,
        manager_email=manager_email,
        message="Supervisory org creation request submitted successfully.",
    )


# ---------------------------------------------------------------------------
# HCM function tools (live Replit API)
# ---------------------------------------------------------------------------


@function_tool
async def get_workday_dashboard_tool() -> WorkdayDashboard:
    """Fetch the Workday HCM dashboard — headcount KPIs, recent hires, and pending approvals.

    Requires WORKDAY_BASE_URL to be configured.

    Returns:
        WorkdayDashboard with KPI summary, headcount breakdowns, recent hires, and pending
        leave approvals.
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    data = await _http_get_dashboard()
    return WorkdayDashboard.model_validate(data)


@function_tool
async def list_workday_employees_tool(
    q: Annotated[
        str | None,
        Field(
            default=None,
            description=(
                "Free-text search across firstName, lastName, email, and employeeNumber."
            ),
        ),
    ] = None,
    department_id: Annotated[
        str | None,
        Field(default=None, description="Filter employees by department UUID."),
    ] = None,
    status: Annotated[
        str | None,
        Field(
            default=None,
            description="Filter by employment status: active, on_leave, or terminated.",
        ),
    ] = None,
) -> list[WorkdayEmployeeSummary]:
    """Search or list employees in the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        q: Free-text search across name, email, and employee number.
        department_id: Filter by department UUID.
        status: Filter by employment status (active, on_leave, terminated).

    Returns:
        List of WorkdayEmployeeSummary records (up to 200).
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    raw = await _http_search_employees(query=q, department_id=department_id, status=status)
    return [WorkdayEmployeeSummary.model_validate(e) for e in raw]


@function_tool
async def get_workday_employee_tool(
    employee_id: Annotated[
        str,
        Field(..., description="UUID of the employee to retrieve."),
    ],
) -> WorkdayEmployeeSummary:
    """Get full details for a single employee from the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        employee_id: UUID of the employee.

    Returns:
        WorkdayEmployeeSummary with full relations (department, jobPosition, manager).
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    data = await _http_get_employee(employee_id)
    return WorkdayEmployeeSummary.model_validate(data)


@function_tool
async def list_workday_leave_requests_tool(
    status: Annotated[
        str | None,
        Field(
            default=None,
            description="Filter by status: pending, approved, or rejected.",
        ),
    ] = None,
    employee_id: Annotated[
        str | None,
        Field(default=None, description="Filter by employee UUID."),
    ] = None,
) -> list[WorkdayLeaveRequest]:
    """List leave requests from the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        status: Filter by request status (pending, approved, rejected).
        employee_id: Filter to a specific employee by UUID.

    Returns:
        List of WorkdayLeaveRequest records.
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    raw = await _http_list_leave_requests(status=status, employee_id=employee_id)
    return [WorkdayLeaveRequest.model_validate(r) for r in raw]


@function_tool
async def decide_workday_leave_tool(
    request_id: Annotated[
        str,
        Field(..., description="UUID of the leave request to approve or reject."),
    ],
    decision: Annotated[
        Literal["approved", "rejected"],
        Field(..., description="Decision to apply: approved or rejected."),
    ],
    note: Annotated[
        str | None,
        Field(default=None, description="Optional note to attach to the decision."),
    ] = None,
) -> WorkdayLeaveDecisionResult:
    """Approve or reject a leave request in the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        request_id: UUID of the leave request.
        decision: approved or rejected.
        note: Optional approver note.

    Returns:
        WorkdayLeaveDecisionResult with the updated request status.
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    data = await _http_decide_leave(request_id, decision, note)
    return WorkdayLeaveDecisionResult.model_validate(data)


@function_tool
async def list_workday_timesheets_tool(
    status: Annotated[
        str | None,
        Field(
            default=None,
            description="Filter by status: draft, submitted, approved, or rejected.",
        ),
    ] = None,
    employee_id: Annotated[
        str | None,
        Field(default=None, description="Filter by employee UUID."),
    ] = None,
) -> list[WorkdayTimesheet]:
    """List timesheets from the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        status: Filter by timesheet status (draft, submitted, approved, rejected).
        employee_id: Filter to a specific employee by UUID.

    Returns:
        List of WorkdayTimesheet records with day-level entries.
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    raw = await _http_list_timesheets(status=status, employee_id=employee_id)
    return [WorkdayTimesheet.model_validate(t) for t in raw]


@function_tool
async def decide_workday_timesheet_tool(
    timesheet_id: Annotated[
        str,
        Field(..., description="UUID of the timesheet to approve or reject."),
    ],
    decision: Annotated[
        Literal["approved", "rejected"],
        Field(..., description="Decision to apply: approved or rejected."),
    ],
    note: Annotated[
        str | None,
        Field(default=None, description="Optional note to attach to the decision."),
    ] = None,
) -> WorkdayTimesheetDecisionResult:
    """Approve or reject a submitted timesheet in the Workday HCM system.

    Requires WORKDAY_BASE_URL to be configured.

    Args:
        timesheet_id: UUID of the timesheet.
        decision: approved or rejected.
        note: Optional approver note.

    Returns:
        WorkdayTimesheetDecisionResult with the updated timesheet status.
    """
    if not _get_base_url():
        raise ValueError(
            "WORKDAY_BASE_URL is not configured. Set it to the Replit HCM app base URL."
        )
    data = await _http_decide_timesheet(timesheet_id, decision, note)
    return WorkdayTimesheetDecisionResult.model_validate(data)
