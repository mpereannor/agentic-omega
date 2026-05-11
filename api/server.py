"""FastAPI server for the BCI HR Onboarding platform.

Endpoints:
    GET  /           — health check
    GET  /scenarios  — list HR scenarios
    POST /agents/run — run a scenario, stream events via SSE
    GET  /audit      — completed run history
    GET  /agents     — HR agent registry
    GET  /status     — run stats
    GET  /events     — SSE stream for live events

Run via:
    uv run python main.py --api
    or directly: uv run uvicorn api.server:app --reload
"""

from __future__ import annotations

import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import asyncio
import datetime
import json
import time
from pathlib import Path
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from agents import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    ToolInputGuardrailTripwireTriggered,
    ToolOutputGuardrailTripwireTriggered,
)

from api.broadcaster import get_broadcaster
from main import run_manager
from utils import emit_execution_summary, setup_run_hooks

app = FastAPI(
    title="BCI HR Onboarding API",
    description="Agentic HR onboarding workflow platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    elapsed = (time.monotonic() - start) * 1000
    print(f"[API] {request.method} {request.url.path} {response.status_code} ({elapsed:.0f}ms)")
    return response


# ── In-memory state ────────────────────────────────────────────────────────

_audit_log: list[dict[str, Any]] = []
_run_count: int = 0
_last_run_at: str | None = None

# ── Static HR agent registry ───────────────────────────────────────────────

HR_AGENTS = [
    {
        "name": "Manager Agent",
        "tools": [
            "read_outlook_email",
            "update_workday_candidate",
            "send_outlook_email",
            "lookup_payroll_dates",
            "run_offer_acceptance",
            "run_orientation_facilitator",
            "run_it_onboarding",
        ],
    },
    {
        "name": "Offer Acceptance Processor",
        "tools": [
            "submit_mintz_background_check",
            "update_relocation_tracker",
        ],
    },
    {
        "name": "Orientation Facilitator",
        "tools": [
            "register_day1_orientation",
            "register_day2_training",
            "update_manager_interview_training",
        ],
    },
    {
        "name": "IT Onboarding Agent",
        "tools": [
            "read_servicenow_ticket",
            "update_servicenow_ticket",
            "lookup_provisioning_matrix",
            "lookup_persona_library",
        ],
    },
    {
        "name": "Excel Specialist",
        "tools": [
            "read_worksheet",
            "write_cell",
            "insert_row",
            "apply_formula",
        ],
    },
]

# ── Helpers ────────────────────────────────────────────────────────────────

def _load_scenarios() -> list[dict[str, Any]]:
    path = Path("data/scenarios.json")
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        {
            "id": s["id"],
            "description": s["description"],
            "email_count": len(s.get("emails", [])),
            "candidate_number": s.get("candidate_number"),
            "requisition_number": s.get("requisition_number"),
        }
        for s in data.get("scenarios", [])
    ]


# ── Endpoints ──────────────────────────────────────────────────────────────

@app.get("/", tags=["health"])
async def health() -> dict[str, str]:
    return {"service": "bci-hr-onboarding", "status": "ok"}


@app.get("/scenarios", tags=["scenarios"])
async def list_scenarios() -> dict[str, Any]:
    scenarios = _load_scenarios()
    return {"scenarios": scenarios, "count": len(scenarios)}


@app.get("/agents", tags=["agents"])
async def list_agents() -> dict[str, Any]:
    return {"agents": HR_AGENTS, "count": len(HR_AGENTS)}


@app.get("/status", tags=["observability"])
async def get_status() -> dict[str, Any]:
    recent = [
        {
            "event_id": r["event_id"],
            "event_type": r.get("scenario_id", "hr_run"),
            "platform": "hr",
            "timestamp": r.get("timestamp", ""),
        }
        for r in _audit_log[-10:]
    ]
    return {
        "run_count": _run_count,
        "last_run_at": _last_run_at,
        "total_events": len(_audit_log),
        "events_by_platform": {"hr": len(_audit_log)} if _audit_log else {},
        "recent": list(reversed(recent)),
    }


@app.get("/audit", tags=["observability"])
async def get_audit(platform: str = "hr") -> dict[str, Any]:
    records = [
        {
            "event_id": r["event_id"],
            "timestamp": r.get("timestamp", ""),
            "platform": "hr",
            "data": {
                "event_type": r.get("scenario_id", "hr_run"),
                "scenario_id": r.get("scenario_id"),
                "trace_id": r.get("trace_id"),
                "status": (r.get("output") or {}).get("status"),
                "email_type": (r.get("output") or {}).get("email_type"),
            },
        }
        for r in _audit_log
    ]
    return {
        "platform": platform,
        "count": len(records),
        "records": list(reversed(records))[:50],
    }


@app.get("/events", tags=["streaming"])
async def sse_events(request: Request) -> StreamingResponse:
    broadcaster = get_broadcaster()

    async def stream() -> AsyncGenerator[str, None]:
        connected_event = {
            "type": "connected",
            "timestamp": datetime.datetime.now().isoformat(),
        }
        yield f"data: {json.dumps(connected_event)}\n\n"
        async for event in broadcaster.subscribe():
            if await request.is_disconnected():
                break
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/agents/run", tags=["agents"])
async def run_scenario(body: dict[str, Any]) -> dict[str, Any]:
    global _run_count, _last_run_at

    scenario_id: str | None = body.get("scenario_id")
    if not scenario_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="scenario_id is required.",
        )

    scenarios_path = Path("data/scenarios.json")
    if not scenarios_path.exists():
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="data/scenarios.json not found.",
        )

    scenarios_data = json.loads(scenarios_path.read_text(encoding="utf-8"))
    all_scenarios = {s["id"]: s for s in scenarios_data.get("scenarios", [])}

    if scenario_id not in all_scenarios:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scenario '{scenario_id}' not found.",
        )

    scenario = all_scenarios[scenario_id]
    emails = scenario.get("emails", [])

    broadcaster = get_broadcaster()
    event_queue: asyncio.Queue = asyncio.Queue()

    async def drain_to_broadcaster() -> None:
        while True:
            event = await event_queue.get()
            if event is None:
                break
            await broadcaster.publish(event)

    drain_task = asyncio.create_task(drain_to_broadcaster())

    run_hooks = setup_run_hooks(verbose=False, event_queue=event_queue)
    trace_id: str | None = None
    session_id: str | None = None
    last_output = None

    await broadcaster.publish({
        "type": "run_start",
        "scenario": scenario_id,
        "email_count": len(emails),
        "timestamp": datetime.datetime.now().isoformat(),
    })

    try:
        for i, email_payload in enumerate(emails):
            await broadcaster.publish({
                "type": "agent_start",
                "agent_name": "Manager Agent",
                "stage_index": i,
                "timestamp": datetime.datetime.now().isoformat(),
            })
            last_output, run_hooks, trace_id, session_id = await run_manager(
                payload=email_payload,
                run_hooks=run_hooks,
                trace_id=trace_id,
                session_id=session_id,
                scenario_name=scenario.get("description", scenario_id),
            )
            await broadcaster.publish({
                "type": "agent_end",
                "agent_name": "Manager Agent",
                "stage_index": i,
                "timestamp": datetime.datetime.now().isoformat(),
            })

        _run_count += 1
        _last_run_at = datetime.datetime.now().isoformat()

        output_dict = last_output.model_dump() if last_output else {}
        record: dict[str, Any] = {
            "event_id": session_id or f"run_{_run_count}",
            "timestamp": _last_run_at,
            "scenario_id": scenario_id,
            "trace_id": trace_id,
            "output": output_dict,
        }
        _audit_log.append(record)

        await broadcaster.publish({
            "type": "run_complete",
            "scenario": scenario_id,
            "session_id": session_id,
            "output": output_dict,
            "timestamp": _last_run_at,
        })

        return {
            "status": "completed",
            "session_id": session_id,
            "scenario": scenario_id,
            "trace_id": trace_id,
            "manager_output": output_dict,
        }

    except (InputGuardrailTripwireTriggered, ToolInputGuardrailTripwireTriggered) as exc:
        await broadcaster.publish({
            "type": "guardrail_blocked",
            "guardrail": "input",
            "scenario": scenario_id,
            "timestamp": datetime.datetime.now().isoformat(),
        })
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Email blocked by input guardrail.",
        ) from exc

    except (OutputGuardrailTripwireTriggered, ToolOutputGuardrailTripwireTriggered) as exc:
        await broadcaster.publish({
            "type": "guardrail_blocked",
            "guardrail": "output",
            "scenario": scenario_id,
            "timestamp": datetime.datetime.now().isoformat(),
        })
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Agent output rejected by guardrail.",
        ) from exc

    except Exception as exc:
        await broadcaster.publish({
            "type": "run_error",
            "scenario": scenario_id,
            "error": str(exc),
            "timestamp": datetime.datetime.now().isoformat(),
        })
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Run failed: {exc}",
        ) from exc

    finally:
        await event_queue.put(None)
        await drain_task
        summary = run_hooks.export_summary()
        emit_execution_summary(summary)
