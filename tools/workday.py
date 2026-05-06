import json
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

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
