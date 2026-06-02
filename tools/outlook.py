import json
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Annotated, Any, Literal

from agents import function_tool
from pydantic import BaseModel, Field

from guardrails import (
    content_moderation_guardrail,
    tool_prompt_injection_and_malware_guardrail,
    request_relevance_guardrail,
)

ROOT_DIR = Path(__file__).resolve().parents[1]
EMAILS_DATA_PATH = ROOT_DIR / "data" / "emails.json"
OUTLOOK_EVENTS_DATA_PATH = (
    ROOT_DIR / "data" / "runtime" / "outlook_orientation_events.json"
)
SENDER_EMAIL = "hroperations@bci.ca"


class SentEmail(BaseModel):
    """Normalized payload returned by send_outlook_email_tool."""

    sender: Annotated[
        str,
        Field(..., description="Address used to send the outbound message."),
    ]
    to: Annotated[
        list[str],
        Field(..., description="Primary recipients the draft was sent to."),
    ]
    subject: Annotated[
        str | None,
        Field(default=None, description="Subject line delivered to the recipient(s)."),
    ]
    text: Annotated[
        str | None,
        Field(default=None, description="Body content that was sent."),
    ]
    cc: Annotated[
        list[str],
        Field(default_factory=list, description="Copied recipients, if any."),
    ]
    attachments: Annotated[
        list[str],
        Field(
            default_factory=list,
            description="Attachment paths included with the email.",
        ),
    ]


class OutlookEmailContact(BaseModel):
    """Email contact details stored in the mock Outlook data."""

    name: Annotated[
        str,
        Field(..., description="Display name for the email participant."),
    ]
    email: Annotated[
        str,
        Field(..., description="Email address for the email participant."),
    ]


class OutlookEmailAttachment(BaseModel):
    """Attachment metadata stored in the mock Outlook data."""

    filename: Annotated[
        str,
        Field(..., description="Attachment file name."),
    ]
    content_type: Annotated[
        str,
        Field(..., description="Attachment MIME type."),
    ]
    summary: Annotated[
        str,
        Field(..., description="Short summary of the attachment contents."),
    ]


class OutlookEmailRecord(BaseModel):
    """Normalized Outlook email record read from the mock inbox data."""

    id: Annotated[
        str,
        Field(..., description="Unique email identifier."),
    ]
    scenario_id: Annotated[
        str,
        Field(..., description="Scenario identifier tied to the email."),
    ]
    thread_id: Annotated[
        str,
        Field(..., description="Thread identifier for related emails."),
    ]
    sender: Annotated[
        OutlookEmailContact,
        Field(..., description="Person or system that sent the email."),
    ]
    to: Annotated[
        list[OutlookEmailContact],
        Field(..., description="Primary recipients on the email."),
    ]
    cc: Annotated[
        list[OutlookEmailContact],
        Field(default_factory=list, description="Copied recipients on the email."),
    ]
    subject: Annotated[
        str,
        Field(..., description="Email subject line."),
    ]
    received_at: Annotated[
        str,
        Field(..., description="ISO timestamp when the email was received."),
    ]
    candidate_number: Annotated[
        str,
        Field(..., description="Candidate number mentioned in the email."),
    ]
    requisition_number: Annotated[
        str,
        Field(..., description="Requisition number mentioned in the email."),
    ]
    candidate_name: Annotated[
        str,
        Field(..., description="Candidate name mentioned in the email."),
    ]
    service_desk_ticket_number: Annotated[
        str | None,
        Field(
            default=None,
            description="Service desk ticket number when present on the email.",
        ),
    ]
    body_text: Annotated[
        str,
        Field(..., description="Plain text email body."),
    ]
    attachments: Annotated[
        list[OutlookEmailAttachment],
        Field(default_factory=list, description="Attachments included on the email."),
    ]


class OutlookEventOrganizer(BaseModel):
    """Organizer details stored in the mock Outlook calendar data."""

    name: Annotated[
        str,
        Field(..., description="Display name of the event organizer."),
    ]
    email: Annotated[
        str,
        Field(..., description="Organizer email address."),
    ]


class OutlookEvent(BaseModel):
    """Normalized Outlook calendar event stored in the mock data."""

    id: Annotated[
        str,
        Field(..., description="Unique event identifier."),
    ]
    name: Annotated[
        str,
        Field(..., description="Calendar event name."),
    ]
    source_sheet_name: Annotated[
        str,
        Field(..., description="Source worksheet name used to derive the event."),
    ]
    start: Annotated[
        str,
        Field(..., description="ISO start datetime for the event."),
    ]
    end: Annotated[
        str,
        Field(..., description="ISO end datetime for the event."),
    ]
    location: Annotated[
        str,
        Field(..., description="Location or hybrid meeting details."),
    ]
    organizer: Annotated[
        OutlookEventOrganizer,
        Field(..., description="Organizer details for the event."),
    ]
    invitees: Annotated[
        list[str],
        Field(..., description="Invitee email addresses on the calendar event."),
    ]
    description: Annotated[
        str,
        Field(..., description="Current event description shown in Outlook."),
    ]


class OutlookEventList(BaseModel):
    """List of mock Outlook events."""

    count: Annotated[
        int,
        Field(..., description="Number of events returned."),
    ]
    events: Annotated[
        list[OutlookEvent],
        Field(..., description="Outlook events sorted by start time."),
    ]


class OutlookEventUpdateResult(BaseModel):
    """Result returned after updating an Outlook event description."""

    status: Annotated[
        Literal["updated"],
        Field(..., description="Update outcome for the event description change."),
    ]
    event: Annotated[
        OutlookEvent,
        Field(..., description="Updated Outlook event payload."),
    ]


def _read_json_file(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}.")
    return data


def _write_json_file(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _load_emails_by_id() -> dict[str, dict[str, Any]]:
    data = _read_json_file(EMAILS_DATA_PATH)
    emails_by_id = data.get("emails_by_id")
    if not isinstance(emails_by_id, dict):
        raise ValueError("Expected `emails_by_id` object in mock Outlook email data.")
    return emails_by_id


def _load_events_data() -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    data = _read_json_file(OUTLOOK_EVENTS_DATA_PATH)
    events_by_id = data.get("events_by_id")
    if not isinstance(events_by_id, dict):
        raise ValueError("Expected `events_by_id` object in mock Outlook events data.")
    return data, events_by_id


def _normalize_email_record(email_data: dict[str, Any]) -> OutlookEmailRecord:
    return OutlookEmailRecord.model_validate(
        {
            "id": email_data["id"],
            "scenario_id": email_data["scenario_id"],
            "thread_id": email_data["thread_id"],
            "sender": email_data["from"],
            "to": email_data["to"],
            "cc": email_data.get("cc", []),
            "subject": email_data["subject"],
            "received_at": email_data["received_at"],
            "candidate_number": email_data["candidate_number"],
            "requisition_number": email_data["requisition_number"],
            "candidate_name": email_data["candidate_name"],
            "service_desk_ticket_number": email_data.get("service_desk_ticket_number"),
            "body_text": email_data["body_text"],
            "attachments": email_data.get("attachments", []),
        }
    )


def _send_via_gmail(
    to: list[str],
    subject: str | None,
    text: str | None,
    cc: list[str],
    user: str,
    app_password: str,
    from_name: str,
) -> None:
    msg = MIMEMultipart()
    msg["From"] = f"{from_name} <{user}>"
    msg["To"] = ", ".join(to)
    msg["Subject"] = subject or "(no subject)"
    if cc:
        msg["Cc"] = ", ".join(cc)
    msg.attach(MIMEText(text or "", "plain"))
    recipients = to + cc
    with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
        smtp.starttls()
        smtp.login(user, app_password)
        smtp.sendmail(user, recipients, msg.as_string())
    print(f"[Gmail SMTP] sent to {', '.join(to)}")


@function_tool(
    tool_input_guardrails=[content_moderation_guardrail],
)
async def send_outlook_email_tool(
    to: list[str],
    subject: str | None = None,
    text: str | None = None,
    cc: list[str] | None = None,
    attachments: list[str] | None = None,
) -> SentEmail:
    """Send an email via SendGrid (when SENDGRID_API_KEY is set) or print a mock dispatch.

    Args:
        to: Primary recipient email addresses.
        subject: Optional subject line.
        text: Optional plain text body.
        cc: Optional copied recipient email addresses.
        attachments: Optional attachment file paths.

    Returns:
        SentEmail containing the normalized outbound email payload.
    """
    cc_list = list() if cc is None else cc
    attachments_list = list() if attachments is None else attachments

    demo_cc_raw = os.environ.get("DEMO_EMAIL_CC", "").strip()
    if demo_cc_raw:
        import random
        demo_cc_addrs = [e.strip() for e in demo_cc_raw.split(",") if e.strip()]
        if demo_cc_addrs:
            cc_list = list(cc_list) + [random.choice(demo_cc_addrs)]

    gmail_user = os.environ.get("GMAIL_USER", "").strip()
    gmail_app_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    from_name = os.environ.get("GMAIL_FROM_NAME", "BCI HR Operations").strip()
    from_email = gmail_user or SENDER_EMAIL

    if gmail_user and gmail_app_password:
        _send_via_gmail(
            to=to,
            subject=subject,
            text=text,
            cc=cc_list,
            user=gmail_user,
            app_password=gmail_app_password,
            from_name=from_name,
        )
    else:
        to_display = ", ".join(to) if to else "[no recipients]"
        cc_display = ", ".join(cc_list) if cc_list else "[none]"
        attachments_display = ", ".join(attachments_list) if attachments_list else "[none]"
        subject_display = subject or "[no subject]"

        print("\n[EMAIL] --------------------------------------------------")
        print(f"   From       : {from_name} <{from_email}>")
        print(f"   To         : {to_display}")
        print(f"   CC         : {cc_display}")
        print(f"   Subject    : {subject_display}")
        print(f"   Attachments: {attachments_display}")
        if text:
            print("\n[EMAIL BODY]")
            print(text)
        else:
            print("\n[EMAIL BODY] (empty)")
        print("[EMAIL] --------------------------------------------------\n")

    return SentEmail(
        sender=from_email,
        to=to,
        subject=subject,
        text=text,
        cc=cc_list,
        attachments=attachments_list,
    )


@function_tool(tool_output_guardrails=[tool_prompt_injection_and_malware_guardrail, request_relevance_guardrail])
async def read_outlook_email_tool(
    email_id: Annotated[
        str,
        Field(..., description="Email identifier from data/emails.json."),
    ],
) -> OutlookEmailRecord:
    """Read a mock Outlook email by its identifier.

    Args:
        email_id: Email ID to retrieve from the stored mock Outlook inbox data.

    Returns:
        OutlookEmailRecord for the requested email.
    """
    emails_by_id = _load_emails_by_id()
    email_data = emails_by_id.get(email_id)
    if email_data is None:
        raise ValueError(f"Outlook email `{email_id}` was not found.")

    return _normalize_email_record(email_data)


@function_tool
async def list_outlook_events_tool() -> OutlookEventList:
    """List all mock Outlook orientation events.

    Args:
        None.

    Returns:
        OutlookEventList containing all stored events sorted by start time.
    """
    _, events_by_id = _load_events_data()
    events = [OutlookEvent.model_validate(event) for event in events_by_id.values()]
    events.sort(key=lambda event: event.start)
    return OutlookEventList(count=len(events), events=events)


@function_tool
async def get_outlook_event_tool(
    event_id: Annotated[
        str,
        Field(..., description="Event identifier from the mock Outlook calendar data."),
    ],
) -> OutlookEvent:
    """Get a mock Outlook orientation event by its identifier.

    Args:
        event_id: Event ID to retrieve from the stored mock Outlook calendar data.

    Returns:
        OutlookEvent for the requested calendar entry.
    """
    _, events_by_id = _load_events_data()
    event_data = events_by_id.get(event_id)
    if event_data is None:
        raise ValueError(f"Outlook event `{event_id}` was not found.")

    return OutlookEvent.model_validate(event_data)


@function_tool(tool_input_guardrails=[content_moderation_guardrail])
async def update_outlook_event_description_tool(
    event_id: Annotated[
        str,
        Field(..., description="Event identifier to update."),
    ],
    description: Annotated[
        str,
        Field(..., description="Replacement description for the stored event."),
    ],
) -> OutlookEventUpdateResult:
    """Update the description of an existing mock Outlook event.

    Args:
        event_id: Event ID to update in the stored mock Outlook calendar data.
        description: New description text to persist for the event.

    Returns:
        OutlookEventUpdateResult containing the updated event.
    """
    data, events_by_id = _load_events_data()
    event_data = events_by_id.get(event_id)
    if event_data is None:
        raise ValueError(f"Outlook event `{event_id}` was not found.")

    event_data["description"] = description
    _write_json_file(OUTLOOK_EVENTS_DATA_PATH, data)

    updated_event = OutlookEvent.model_validate(event_data)
    print("\n[Outlook Event Update] ----------------------------------------------")
    print(f"Event ID    : {updated_event.id}")
    print(f"Event Name  : {updated_event.name}")
    print("Description : updated")
    print("[Outlook Event Update] ----------------------------------------------\n")

    return OutlookEventUpdateResult(status="updated", event=updated_event)
