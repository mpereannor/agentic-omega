import json
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

from agents import function_tool
from pydantic import BaseModel, Field

from guardrails import (
    content_moderation_guardrail,
    tool_prompt_injection_and_malware_guardrail,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
SERVICENOW_TICKETS_DATA_PATH = (
    ROOT_DIR / "data" / "runtime" / "servicenow_ticket_info.json"
)
DEFAULT_COMMENT_AUTHOR = "BCI IT Onboarding Agent"


class ServiceNowPerson(BaseModel):
    """Person details stored in the mock ServiceNow data."""

    name: Annotated[
        str,
        Field(..., description="Display name for the person."),
    ]
    email: Annotated[
        str | None,
        Field(default=None, description="Email address for the person when present."),
    ]


class ServiceNowTicketComment(BaseModel):
    """Comment entry stored on a mock ServiceNow ticket."""

    author: Annotated[
        str,
        Field(..., description="Author name shown on the ticket comment."),
    ]
    timestamp: Annotated[
        str,
        Field(..., description="ISO timestamp when the comment was added."),
    ]
    text: Annotated[
        str,
        Field(..., description="Comment text added to the ticket."),
    ]


class ServiceNowTicketRecord(BaseModel):
    """Normalized ServiceNow ticket record read from the mock data."""

    ticket_number: Annotated[
        str,
        Field(..., description="ServiceNow request item number."),
    ]
    scenario_id: Annotated[
        str,
        Field(..., description="Scenario identifier tied to the ticket."),
    ]
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number associated with the ticket."),
    ]
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number associated with the ticket."),
    ]
    opened_at: Annotated[
        str,
        Field(..., description="ISO timestamp when the ticket was opened."),
    ]
    state: Annotated[
        str,
        Field(..., description="Current ticket state."),
    ]
    request_type: Annotated[
        str,
        Field(..., description="Request type stored for the ticket."),
    ]
    short_description: Annotated[
        str,
        Field(..., description="Short summary shown for the ticket."),
    ]
    description: Annotated[
        str,
        Field(..., description="Main ticket description stored on the record."),
    ]
    assignment_group: Annotated[
        str,
        Field(..., description="Current assignment group."),
    ]
    requested_for: Annotated[
        ServiceNowPerson,
        Field(..., description="Requested-for person details."),
    ]
    requester: Annotated[
        ServiceNowPerson,
        Field(..., description="Requester details."),
    ]
    current_comments: Annotated[
        list[ServiceNowTicketComment],
        Field(default_factory=list, description="All current ticket comments."),
    ]
    existing_recommendation_block: Annotated[
        str | None,
        Field(
            default=None,
            description="Existing recommendation block when one is already stored.",
        ),
    ]


class ServiceNowTicketList(BaseModel):
    """List of mock ServiceNow tickets."""

    count: Annotated[
        int,
        Field(..., description="Number of tickets returned."),
    ]
    tickets: Annotated[
        list[ServiceNowTicketRecord],
        Field(..., description="ServiceNow tickets sorted by ticket number."),
    ]


class ServiceNowTicketCommentUpdateResult(BaseModel):
    """Result returned after adding a comment to a mock ServiceNow ticket."""

    status: Annotated[
        Literal["comment_added"],
        Field(..., description="Outcome of the ticket comment update."),
    ]
    ticket: Annotated[
        ServiceNowTicketRecord,
        Field(
            ..., description="Updated ticket payload after the new comment was added."
        ),
    ]
    added_comment: Annotated[
        ServiceNowTicketComment,
        Field(..., description="Newly appended ticket comment."),
    ]


def _read_json_file(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}.")
    return data


def _write_json_file(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _load_tickets_data() -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    data = _read_json_file(SERVICENOW_TICKETS_DATA_PATH)
    tickets_by_number = data.get("tickets_by_number")
    if not isinstance(tickets_by_number, dict):
        raise ValueError(
            "Expected `tickets_by_number` object in mock ServiceNow ticket data."
        )
    return data, tickets_by_number


def _normalize_ticket_record(ticket_data: dict[str, Any]) -> ServiceNowTicketRecord:
    return ServiceNowTicketRecord.model_validate(ticket_data)


def _build_comment(author: str, text: str) -> ServiceNowTicketComment:
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    return ServiceNowTicketComment(author=author, timestamp=timestamp, text=text)


@function_tool(tool_output_guardrails=[tool_prompt_injection_and_malware_guardrail])
async def list_servicenow_tickets_tool() -> ServiceNowTicketList:
    """List all mock ServiceNow tickets.

    Args:
        None.

    Returns:
        ServiceNowTicketList containing all stored tickets.
    """
    _, tickets_by_number = _load_tickets_data()
    tickets = [
        ServiceNowTicketRecord.model_validate(ticket)
        for ticket in tickets_by_number.values()
    ]
    tickets.sort(key=lambda ticket: ticket.ticket_number)
    return ServiceNowTicketList(count=len(tickets), tickets=tickets)


@function_tool(tool_output_guardrails=[tool_prompt_injection_and_malware_guardrail])
async def get_servicenow_ticket_tool(
    ticket_number: Annotated[
        str,
        Field(..., description="Ticket number from the mock ServiceNow data."),
    ],
) -> ServiceNowTicketRecord:
    """Get a mock ServiceNow ticket by its ticket number.

    Args:
        ticket_number: Ticket number to retrieve from the stored mock ServiceNow data.

    Returns:
        ServiceNowTicketRecord for the requested ticket.
    """
    _, tickets_by_number = _load_tickets_data()
    ticket_data = tickets_by_number.get(ticket_number)
    if ticket_data is None:
        raise ValueError(f"ServiceNow ticket `{ticket_number}` was not found.")

    return _normalize_ticket_record(ticket_data)


@function_tool(tool_input_guardrails=[content_moderation_guardrail])
async def add_servicenow_ticket_comment_tool(
    ticket_number: Annotated[
        str,
        Field(..., description="Ticket number to update with a new comment."),
    ],
    comment_text: Annotated[
        str,
        Field(..., description="Comment text to append to the ticket."),
    ],
    author: Annotated[
        str,
        Field(
            default=DEFAULT_COMMENT_AUTHOR,
            description="Comment author name shown on the ticket update.",
        ),
    ] = DEFAULT_COMMENT_AUTHOR,
) -> ServiceNowTicketCommentUpdateResult:
    """Append a new comment to an existing mock ServiceNow ticket.

    This tool adds a comment entry to the ticket and does not modify the ticket
    description.

    Args:
        ticket_number: Ticket number to update in the stored mock ServiceNow data.
        comment_text: New comment text to append to the ticket.
        author: Display name to store as the comment author.

    Returns:
        ServiceNowTicketCommentUpdateResult containing the updated ticket and the
        newly added comment.
    """
    data, tickets_by_number = _load_tickets_data()
    ticket_data = tickets_by_number.get(ticket_number)
    if ticket_data is None:
        raise ValueError(f"ServiceNow ticket `{ticket_number}` was not found.")

    comments = ticket_data.setdefault("current_comments", [])
    if not isinstance(comments, list):
        raise ValueError(
            f"ServiceNow ticket `{ticket_number}` has invalid `current_comments` data."
        )

    added_comment = _build_comment(author=author, text=comment_text)
    comments.append(added_comment.model_dump())
    _write_json_file(SERVICENOW_TICKETS_DATA_PATH, data)

    updated_ticket = _normalize_ticket_record(ticket_data)
    print("\n[ServiceNow Ticket Update] ------------------------------------------")
    print(f"Ticket Number : {updated_ticket.ticket_number}")
    print(f"Author        : {added_comment.author}")
    print("Action        : comment added")
    print("[ServiceNow Ticket Update] ------------------------------------------\n")

    return ServiceNowTicketCommentUpdateResult(
        status="comment_added",
        ticket=updated_ticket,
        added_comment=added_comment,
    )
