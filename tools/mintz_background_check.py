from typing import Annotated, Literal

from agents import function_tool
from pydantic import BaseModel, Field

MINTZ_BACKGROUND_CHECK_ENDPOINT = (
    "https://api.mintzglobalscreening.com/v1/background-checks"
)
DEFAULT_CHECK_TYPE = "national_criminal_record_check"


class MintzBackgroundCheckSubmission(BaseModel):
    """Normalized payload returned by submit_mintz_background_check_tool."""

    provider: Annotated[
        Literal["mintz"],
        Field(
            ...,
            description="Background check provider that received the mock submission.",
        ),
    ]
    status: Annotated[
        Literal["submitted"],
        Field(..., description="Submission status returned by the mock provider."),
    ]
    message: Annotated[
        str,
        Field(
            ...,
            description="Human-readable confirmation that the background check was submitted.",
        ),
    ]
    endpoint: Annotated[
        str,
        Field(
            ..., description="Mock endpoint the background check request was sent to."
        ),
    ]
    check_type: Annotated[
        str,
        Field(..., description="Type of background check requested for the candidate."),
    ]
    candidate: Annotated[
        dict[str, str],
        Field(..., description="Candidate fields included in the mock request body."),
    ]


@function_tool
async def submit_mintz_background_check_tool(
    first_name: Annotated[str, Field(..., description="Candidate first name.")],
    last_name: Annotated[str, Field(..., description="Candidate last name.")],
    email: Annotated[str, Field(..., description="Candidate email address.")],
) -> MintzBackgroundCheckSubmission:
    """Submit a mock Mintz background check request for a candidate.

    This tool does not make a real network call. It only prints the endpoint and
    payload that would be sent to a Mintz-style background check API, then
    returns a fake success result.

    Args:
        first_name: Candidate first name.
        last_name: Candidate last name.
        email: Candidate email address.

    Returns:
        MintzBackgroundCheckSubmission containing the mock submission details
        and a fake submitted status.
    """
    candidate_payload = {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
    }

    request_payload = {
        "candidate": candidate_payload,
        "check_type": DEFAULT_CHECK_TYPE,
    }

    print("\n[Mintz Background Check Mock] ----------------------------------------")
    print("Method   : POST")
    print(f"Endpoint : {MINTZ_BACKGROUND_CHECK_ENDPOINT}")
    print(f"Payload  : {request_payload}")
    print("[Mintz Background Check Mock] ----------------------------------------\n")

    return MintzBackgroundCheckSubmission(
        provider="mintz",
        status="submitted",
        message="Background check submitted successfully.",
        endpoint=MINTZ_BACKGROUND_CHECK_ENDPOINT,
        check_type=DEFAULT_CHECK_TYPE,
        candidate=candidate_payload,
    )
