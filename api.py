"""FastAPI shim to trigger the workflow via HTTP.

Run locally:
    uv run uvicorn api:app --reload
Open docs:
    http://localhost:8000/docs
Request body (paste into /docs):
{
    "email_id": "email_offer_acceptance_ava_ross"
}

Example:
    curl -X POST "http://localhost:8000/agents/run" \
      -H "accept: application/json" \
      -H "Content-Type: application/json" \
      -d '{
        "email_id": "email_offer_acceptance_ava_ross"
      }'
"""

from typing import Annotated, Any

from fastapi import FastAPI, HTTPException, status
from agents import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    ToolInputGuardrailTripwireTriggered,
    ToolOutputGuardrailTripwireTriggered,
)
from pydantic import BaseModel, Field

from custom_agents import ManagerOutput
from main import run_manager
from utils import emit_execution_summary, setup_run_hooks

app = FastAPI(
    title="Agent API",
    description="API surface area that runs the HR Manager workflow.",
)


class ManagerRunResponse(BaseModel):
    """Schema returned by the run endpoint with run context."""

    manager_output: Annotated[
        ManagerOutput,
        Field(..., description="Structured output from the manager agent."),
    ]
    input_payload: Annotated[
        dict[str, Any],
        Field(..., description="Input payload provided to the workflow."),
    ]
    trace_id: Annotated[
        str,
        Field(..., description="Trace identifier for observability tooling."),
    ]
    session_id: Annotated[
        str,
        Field(..., description="Session identifier used for the run."),
    ]
    scenario_name: Annotated[
        str | None,
        Field(default=None, description="Scenario name, if provided by the caller."),
    ]


@app.get("/", tags=["health"])
async def read_root() -> dict[str, str]:
    """Confirm the service is alive."""
    return {"service": "bci-hr-approval", "status": "ok"}


@app.post(
    "/agents/run",
    tags=["agents"],
    response_model=ManagerRunResponse,
    summary="Execute the HR Manager workflow",
    status_code=status.HTTP_200_OK,
)
async def run_agents_endpoint(
    payload: dict[str, Any],
    trace_id: str | None = None,
    session_id: str | None = None,
    scenario_name: str | None = None,
) -> ManagerRunResponse:
    """Execute the HR Manager for the provided email payload."""

    run_hooks = setup_run_hooks(verbose=False)
    try:
        output, run_hooks, resolved_trace_id, resolved_session_id = await run_manager(
            payload,
            run_hooks=run_hooks,
            trace_id=trace_id,
            session_id=session_id,
            scenario_name=scenario_name,
        )
        return ManagerRunResponse(
            manager_output=output,
            input_payload=payload,
            trace_id=resolved_trace_id,
            session_id=resolved_session_id,
            scenario_name=scenario_name,
        )
    except (InputGuardrailTripwireTriggered, ToolInputGuardrailTripwireTriggered) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Request blocked because the email violated an input guardrail.",
        ) from exc
    except (OutputGuardrailTripwireTriggered, ToolOutputGuardrailTripwireTriggered) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Agent response was rejected by an output guardrail.",
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution failed unexpectedly: {exc}",
        ) from exc
    finally:
        summary = run_hooks.export_summary()
        emit_execution_summary(summary)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
