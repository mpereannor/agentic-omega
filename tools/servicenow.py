import base64
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Annotated, Any, Literal

import httpx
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


class ServiceNowTicketCreateResult(BaseModel):
    """Result returned after creating a new ServiceNow ticket."""

    status: Annotated[
        Literal["created"],
        Field(..., description="Outcome of the ticket creation."),
    ]
    ticket: Annotated[
        ServiceNowTicketRecord,
        Field(..., description="Newly created ticket payload."),
    ]


# ---------------------------------------------------------------------------
# Local JSON helpers (fallback when SERVICENOW_BASE_URL is not set)
# ---------------------------------------------------------------------------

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


_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE
)


def _is_uuid(s: str) -> bool:
    return bool(_UUID_RE.match(s))


async def _find_or_create_real_ticket_uuid(
    ticket_number: str, local_ticket: dict[str, Any]
) -> str:
    """Return the real API UUID for a RITM-format ticket number.

    Searches existing real tickets for one whose title contains the RITM marker.
    Creates a new ticket in the real API if none is found.
    """
    base = _get_base_url()
    marker = f"[{ticket_number}]"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{base}/api/tickets", headers=_get_auth_headers())
        r.raise_for_status()
        tickets = r.json()
    for t in tickets:
        if marker in t.get("title", ""):
            return t["id"]
    # Not found — create a matching ticket in the real API.
    category_id = await _http_get_default_category_id()
    short_desc = local_ticket.get("short_description", ticket_number)
    desc = local_ticket.get("description", "")
    if len(desc) < 5:
        desc = f"IT onboarding request: {short_desc}"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(
            f"{base}/api/tickets",
            json={
                "title": f"{marker} {short_desc}"[:200],
                "description": desc[:5000],
                "categoryId": category_id,
                "priority": "MEDIUM",
            },
            headers=_get_auth_headers(),
        )
        r.raise_for_status()
        created = r.json()
    print(
        f"\n[ServiceNow] Created real ticket {created['number']} for {ticket_number}"
        f" (UUID: {created['id'][:8]}...)\n"
    )
    return created["id"]


# ---------------------------------------------------------------------------
# HTTP client helpers (used when SERVICENOW_BASE_URL is set)
# ---------------------------------------------------------------------------

def _get_base_url() -> str | None:
    return os.environ.get("SERVICENOW_BASE_URL", "").strip() or None


def _get_auth_headers() -> dict[str, str]:
    email = os.environ.get("SERVICENOW_AGENT_EMAIL", "agent.taylor@service-now.local")
    token = base64.b64encode(email.encode()).decode()
    return {"Authorization": f"Bearer {token}"}


def _map_replit_ticket_to_record(data: dict[str, Any]) -> dict[str, Any]:
    """Translate a Replit API ticket object to our ServiceNowTicketRecord shape."""
    requester = data.get("requester") or {}
    comments = [
        {
            "author": c.get("author", {}).get("displayName", ""),
            "timestamp": c.get("createdAt", ""),
            "text": c.get("body", ""),
        }
        for c in data.get("comments", [])
    ]
    return {
        "ticket_number": data["id"],  # UUID — used for subsequent API calls
        "scenario_id": "",
        "candidate_number": "",
        "requisition_number": "",
        "opened_at": data.get("createdAt", ""),
        "state": data.get("status", "NEW"),
        "request_type": (data.get("category") or {}).get("name", "general"),
        "short_description": f"[{data.get('number', '')}] {data.get('title', '')}",
        "description": data.get("description", ""),
        "assignment_group": (data.get("assignee") or {}).get("displayName", "Unassigned"),
        "requested_for": {
            "name": requester.get("displayName", ""),
            "email": requester.get("email"),
        },
        "requester": {
            "name": requester.get("displayName", ""),
            "email": requester.get("email"),
        },
        "current_comments": comments,
        "existing_recommendation_block": None,
    }


_cached_category_id: str | None = None


async def _http_get_default_category_id() -> str:
    env_id = os.environ.get("SERVICENOW_CATEGORY_ID", "").strip()
    if env_id:
        return env_id
    global _cached_category_id
    if _cached_category_id:
        return _cached_category_id
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            f"{base}/api/categories", headers=_get_auth_headers()
        )
        response.raise_for_status()
        cats = response.json()
    active = [c for c in cats if c.get("active", True)]
    _cached_category_id = active[0]["id"]
    return _cached_category_id


async def _http_list_tickets() -> list[dict[str, Any]]:
    base = _get_base_url()
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            f"{base}/api/tickets", headers=_get_auth_headers()
        )
        response.raise_for_status()
        data = response.json()
    raw = data if isinstance(data, list) else data.get("tickets", data.get("result", []))
    return [_map_replit_ticket_to_record(t) for t in raw]


async def _http_get_ticket(
    ticket_id: str, local_ticket: dict[str, Any] | None = None
) -> dict[str, Any]:
    base = _get_base_url()
    if not _is_uuid(ticket_id):
        if local_ticket is None:
            raise ValueError(
                f"Cannot resolve non-UUID ticket ID {ticket_id!r} without local ticket data."
            )
        ticket_id = await _find_or_create_real_ticket_uuid(ticket_id, local_ticket)
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(
            f"{base}/api/tickets/{ticket_id}", headers=_get_auth_headers()
        )
        response.raise_for_status()
        data = response.json()
    return _map_replit_ticket_to_record(data.get("result", data))


async def _http_create_ticket(payload: dict[str, Any]) -> dict[str, Any]:
    """Translate our internal payload to Replit's required shape and POST."""
    base = _get_base_url()
    category_id = await _http_get_default_category_id()
    replit_payload = {
        "title": (payload.get("short_description") or "New HR ticket")[:200],
        "description": (payload.get("description") or "HR onboarding request.")[:5000],
        "categoryId": category_id,
        "priority": "MEDIUM",
    }
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(
            f"{base}/api/tickets", json=replit_payload, headers=_get_auth_headers()
        )
        response.raise_for_status()
        data = response.json()
    return _map_replit_ticket_to_record(data.get("result", data))


async def _http_add_comment(
    ticket_id: str,
    author: str,
    text: str,
    local_ticket: dict[str, Any] | None = None,
) -> str:
    """Post a comment and return the resolved UUID (used for the follow-up GET)."""
    base = _get_base_url()
    if not _is_uuid(ticket_id):
        if local_ticket is None:
            raise ValueError(
                f"Cannot resolve non-UUID ticket ID {ticket_id!r} without local ticket data."
            )
        ticket_id = await _find_or_create_real_ticket_uuid(ticket_id, local_ticket)
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.post(
            f"{base}/api/tickets/{ticket_id}/comments",
            json={"body": text, "internal": False},
            headers=_get_auth_headers(),
        )
        response.raise_for_status()
    return ticket_id


# ---------------------------------------------------------------------------
# Function tools
# ---------------------------------------------------------------------------

async def create_new_scenario_ticket(
    candidate_number: str,
    requisition_number: str,
    candidate_name: str,
    scenario_id: str,
) -> str:
    """Create a fresh IT-onboarding ServiceNow ticket for a scenario run.

    Returns the new ticket number (e.g. 'RITM0026004').
    """
    opened_at = datetime.now().astimezone().isoformat(timespec="seconds")
    short_description = f"IT Onboarding - {candidate_name} ({candidate_number})"
    description = (
        f"New hire IT onboarding ticket for {candidate_name}.\n"
        f"Candidate: {candidate_number} | Requisition: {requisition_number}"
    )
    payload: dict[str, Any] = {
        "short_description": short_description,
        "request_type": "it_access_request",
        "candidate_number": candidate_number,
        "requisition_number": requisition_number,
        "description": description,
        "scenario_id": scenario_id,
        "opened_at": opened_at,
        "state": "open",
        "assignment_group": "IT Onboarding",
        "requested_for": {"name": candidate_name, "email": None},
        "requester": {"name": DEFAULT_COMMENT_AUTHOR, "email": "hroperations@bci.ca"},
        "current_comments": [],
        "existing_recommendation_block": None,
    }

    if _get_base_url():
        try:
            result_data = await _http_create_ticket(payload)
            ticket = ServiceNowTicketRecord.model_validate(result_data)
            print(f"\n[ServiceNow] New ticket created via HTTP: {ticket.ticket_number}\n")
            return ticket.ticket_number
        except Exception as e:
            print(f"[ServiceNow WARNING] HTTP ticket creation failed, falling back to local JSON: {e}")

    data, tickets_by_number = _load_tickets_data()
    existing_nums = [
        int(k.replace("RITM", "")) for k in tickets_by_number if k.startswith("RITM")
    ]
    next_num = max(existing_nums, default=0) + 1
    ticket_number = f"RITM{next_num:07d}"
    payload["ticket_number"] = ticket_number
    tickets_by_number[ticket_number] = payload
    _write_json_file(SERVICENOW_TICKETS_DATA_PATH, data)

    print(f"\n[ServiceNow] New ticket created locally: {ticket_number}")
    print(f"  For: {candidate_name} ({candidate_number})\n")

    return ticket_number


@function_tool(tool_output_guardrails=[tool_prompt_injection_and_malware_guardrail])
async def list_servicenow_tickets_tool() -> ServiceNowTicketList:
    """List all ServiceNow tickets.

    When SERVICENOW_BASE_URL is set, fetches live tickets from the Replit mock API.
    Otherwise reads from the local JSON file.

    Args:
        None.

    Returns:
        ServiceNowTicketList containing all stored tickets.
    """
    if _get_base_url():
        try:
            raw_tickets = await _http_list_tickets()
            tickets = [ServiceNowTicketRecord.model_validate(t) for t in raw_tickets]
            tickets.sort(key=lambda t: t.ticket_number)
            return ServiceNowTicketList(count=len(tickets), tickets=tickets)
        except Exception as e:
            print(f"[ServiceNow WARNING] list_tickets HTTP call failed, falling back to local JSON: {e}")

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
        Field(..., description="Ticket number to retrieve."),
    ],
) -> ServiceNowTicketRecord:
    """Get a ServiceNow ticket by its ticket number.

    When SERVICENOW_BASE_URL is set, fetches from the Replit mock API.
    Otherwise reads from the local JSON file.

    Args:
        ticket_number: Ticket number to retrieve.

    Returns:
        ServiceNowTicketRecord for the requested ticket.
    """
    _, tickets_by_number = _load_tickets_data()
    local_ticket = tickets_by_number.get(ticket_number)

    if _get_base_url():
        try:
            data = await _http_get_ticket(ticket_number, local_ticket)
            return ServiceNowTicketRecord.model_validate(data)
        except Exception as e:
            print(f"[ServiceNow WARNING] get_ticket({ticket_number}) HTTP call failed, falling back to local JSON: {e}")

    if local_ticket is None:
        raise ValueError(f"ServiceNow ticket `{ticket_number}` was not found.")
    return _normalize_ticket_record(local_ticket)


@function_tool
async def create_servicenow_ticket_tool(
    short_description: Annotated[
        str,
        Field(..., description="Short summary for the new ticket."),
    ],
    request_type: Annotated[
        str,
        Field(
            ...,
            description=(
                "Request type. One of: it_access_request, offer_acceptance, "
                "background_check, orientation, equipment_request."
            ),
        ),
    ],
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number associated with this ticket."),
    ],
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number associated with this ticket."),
    ],
    requested_for_name: Annotated[
        str,
        Field(..., description="Display name of the person the ticket is for."),
    ],
    requested_for_email: Annotated[
        str | None,
        Field(default=None, description="Email of the person the ticket is for."),
    ] = None,
    description: Annotated[
        str,
        Field(default="", description="Full ticket description."),
    ] = "",
    scenario_id: Annotated[
        str,
        Field(default="", description="Scenario identifier to tag on the ticket."),
    ] = "",
) -> ServiceNowTicketCreateResult:
    """Create a new ServiceNow ticket for an HR onboarding milestone.

    When SERVICENOW_BASE_URL is set, POSTs to the Replit mock API.
    Otherwise writes directly to the local JSON file.

    Args:
        short_description: Short summary for the new ticket.
        request_type: Category (it_access_request, offer_acceptance, background_check, etc.).
        candidate_number: Candidate number for the ticket.
        requisition_number: Requisition number for the ticket.
        requested_for_name: Display name of the person the ticket is for.
        requested_for_email: Email of the person the ticket is for.
        description: Full ticket description.
        scenario_id: Scenario identifier to tag on the ticket.

    Returns:
        ServiceNowTicketCreateResult with the newly created ticket.
    """
    opened_at = datetime.now().astimezone().isoformat(timespec="seconds")
    payload: dict[str, Any] = {
        "short_description": short_description,
        "request_type": request_type,
        "candidate_number": candidate_number,
        "requisition_number": requisition_number,
        "description": description,
        "scenario_id": scenario_id,
        "opened_at": opened_at,
        "state": "open",
        "assignment_group": "IT Onboarding",
        "requested_for": {"name": requested_for_name, "email": requested_for_email},
        "requester": {"name": DEFAULT_COMMENT_AUTHOR, "email": "hroperations@bci.ca"},
        "current_comments": [],
        "existing_recommendation_block": None,
    }

    if _get_base_url():
        result_data = await _http_create_ticket(payload)
        ticket = ServiceNowTicketRecord.model_validate(result_data)
    else:
        # Assign a local ticket number and persist to the JSON file.
        data, tickets_by_number = _load_tickets_data()
        existing_nums = [
            int(k.replace("RITM", "")) for k in tickets_by_number if k.startswith("RITM")
        ]
        next_num = max(existing_nums, default=0) + 1
        ticket_number = f"RITM{next_num:07d}"
        payload["ticket_number"] = ticket_number
        tickets_by_number[ticket_number] = payload
        _write_json_file(SERVICENOW_TICKETS_DATA_PATH, data)
        ticket = ServiceNowTicketRecord.model_validate(payload)

    print("\n[ServiceNow Ticket Created] -----------------------------------------")
    print(f"Ticket Number  : {ticket.ticket_number}")
    print(f"Request Type   : {ticket.request_type}")
    print(f"Requested For  : {ticket.requested_for.name}")
    print(f"Short Desc     : {ticket.short_description}")
    print("[ServiceNow Ticket Created] -----------------------------------------\n")

    return ServiceNowTicketCreateResult(status="created", ticket=ticket)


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
    """Append a new comment to an existing ServiceNow ticket.

    When SERVICENOW_BASE_URL is set, POSTs to the Replit mock API.
    Otherwise writes directly to the local JSON file.

    Args:
        ticket_number: Ticket number to update.
        comment_text: New comment text to append.
        author: Display name for the comment author.

    Returns:
        ServiceNowTicketCommentUpdateResult containing the updated ticket and the
        newly added comment.
    """
    added_comment = _build_comment(author=author, text=comment_text)

    if _get_base_url():
        try:
            _, tickets_by_number = _load_tickets_data()
            local_ticket = tickets_by_number.get(ticket_number)
            resolved_uuid = await _http_add_comment(
                ticket_number, author=author, text=comment_text, local_ticket=local_ticket
            )
            ticket_data = await _http_get_ticket(resolved_uuid)
            updated_ticket = ServiceNowTicketRecord.model_validate(ticket_data)

            print("\n[ServiceNow Ticket Update] ------------------------------------------")
            print(f"Ticket Number : {updated_ticket.ticket_number}")
            print(f"Author        : {added_comment.author}")
            print("Action        : comment added via HTTP API")
            print("[ServiceNow Ticket Update] ------------------------------------------\n")

            return ServiceNowTicketCommentUpdateResult(
                status="comment_added",
                ticket=updated_ticket,
                added_comment=added_comment,
            )
        except Exception as e:
            print(f"[ServiceNow WARNING] add_comment({ticket_number}) HTTP call failed, falling back to local JSON: {e}")

    data, tickets_by_number = _load_tickets_data()
    ticket_data = tickets_by_number.get(ticket_number)
    if ticket_data is None:
        raise ValueError(f"ServiceNow ticket `{ticket_number}` was not found.")

    comments = ticket_data.setdefault("current_comments", [])
    if not isinstance(comments, list):
        raise ValueError(
            f"ServiceNow ticket `{ticket_number}` has invalid `current_comments` data."
        )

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
