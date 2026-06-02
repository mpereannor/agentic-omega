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

import sys, os

# Reconfigure stdout/stderr to UTF-8 at the C level before any imports.
# Must happen before _CharSafeWriter is applied; if reconfigure is unavailable
# (non-TextIOWrapper stdout, e.g. pytest capture), the wrapper below takes over.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
except Exception:
    pass


class _CharSafeWriter:
    """Belt-and-suspenders fallback: replaces unencodable characters before
    they reach the codec when reconfigure() was not available above.

    Applied before all other imports so logging.StreamHandler instances
    created during module loading capture the wrapped stream, not the raw
    cp1252 stream.
    """
    def __init__(self, stream):
        self._stream = stream

    def write(self, s: str) -> int:
        if isinstance(s, str):
            enc = getattr(self._stream, "encoding", None) or "utf-8"
            try:
                s = s.encode(enc, errors="replace").decode(enc)
            except Exception:
                s = s.encode("ascii", errors="replace").decode("ascii")
        try:
            return self._stream.write(s)
        except (UnicodeEncodeError, UnicodeDecodeError):
            safe = s.encode("ascii", errors="replace").decode("ascii") if isinstance(s, str) else ""
            try:
                return self._stream.write(safe)
            except Exception:
                return 0

    def writelines(self, lines) -> None:
        for line in lines:
            self.write(str(line))

    def __getattr__(self, name: str):
        return getattr(self._stream, name)


sys.stdout = _CharSafeWriter(sys.stdout)  # type: ignore[assignment]
sys.stderr = _CharSafeWriter(sys.stderr)  # type: ignore[assignment]

# Propagate UTF-8 mode to StatReload child processes (inherited at subprocess startup)
os.environ["PYTHONUTF8"] = "1"

import asyncio
import copy
import datetime
import json
import time
import traceback
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, AsyncGenerator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from agents import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    ToolInputGuardrailTripwireTriggered,
    ToolOutputGuardrailTripwireTriggered,
)

from api.broadcaster import get_broadcaster
from main import run_manager
from utils import emit_execution_summary, setup_run_hooks, summarize_costs

_SERVER_ROOT = Path(__file__).resolve().parent.parent

_RUNTIME_DIR = _SERVER_ROOT / "data" / "runtime"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Populate runtime fixtures only when missing — preserves state across restarts.
    if not _RUNTIME_DIR.exists():
        from scripts.reset_runtime_data import restore_runtime_data
        restore_runtime_data()
        print("[Server] Runtime data initialised from fixtures.")
    yield


app = FastAPI(
    title="BCI HR Onboarding API",
    description="Agentic HR onboarding workflow platform.",
    lifespan=lifespan,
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

# Two independent run slots — pipeline and manual run concurrently
_pipeline_run: dict[str, Any] | None = None
_pipeline_task: asyncio.Task | None = None
_manual_run: dict[str, Any] | None = None
_manual_task: asyncio.Task | None = None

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

_EMAIL_LABEL_MAP: dict[str, str] = {
    "offer_acceptance":        "Offer Acceptance",
    "interview_notes":         "Interview Notes",
    "reference_check":         "Reference Check",
    "background_check":        "Background Check",
    "start_date_confirmation": "Start Date Confirmation",
    "bypass_decision":         "Manager Bypass Decision",
    "servicenow_ticket":       "IT Provisioning (ServiceNow)",
    "department_announcement": "Department Announcement",
    "irrelevant":              "Irrelevant / Guardrail Test",
}


def _email_label(email_id: str) -> str:
    for key, label in _EMAIL_LABEL_MAP.items():
        if key in email_id:
            return label
    return email_id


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
            "workday_key": s.get("workday_lookup_key"),
            "service_desk_tickets": s.get("service_desk_ticket_numbers", []),
            "orientation_events": s.get("orientation_event_ids", []),
            "email_types": [_email_label(e["email_id"]) for e in s.get("emails", [])],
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


@app.get("/files/excel/{filename}", tags=["files"])
async def serve_excel(filename: str) -> FileResponse:
    safe = Path(filename).name
    for base in [_SERVER_ROOT / "data" / "runtime" / "excels", _SERVER_ROOT / "data" / "excels"]:
        candidate = base / safe
        if candidate.exists():
            return FileResponse(
                path=str(candidate),
                filename=safe,
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
    raise HTTPException(status_code=404, detail=f"File not found: {safe}")


@app.get("/workday/candidates", tags=["workday"])
async def get_workday_candidates() -> dict[str, Any]:
    path = _SERVER_ROOT / "data" / "runtime" / "workday_candidate_info.json"
    if not path.exists():
        return {"candidates": [], "count": 0}
    data = json.loads(path.read_text(encoding="utf-8"))
    records = list(data.get("candidate_records_by_key", {}).values())
    return {"candidates": records, "count": len(records)}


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
                "token_usage": r.get("token_usage"),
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


async def _execute_scenario(
    scenario_id: str,
    scenario: dict[str, Any],
    emails: list[dict[str, Any]],
    run_mode: str = "pipeline",
) -> None:
    """Background task: run the full scenario pipeline and broadcast SSE events."""
    global _pipeline_run, _pipeline_task, _manual_run, _manual_task, _run_count, _last_run_at, _audit_log

    broadcaster = get_broadcaster()
    event_queue: asyncio.Queue = asyncio.Queue()

    async def drain_to_broadcaster() -> None:
        while True:
            event = await event_queue.get()
            if event is None:
                break
            event["run_mode"] = run_mode
            await broadcaster.publish(event)

    drain_task = asyncio.create_task(drain_to_broadcaster())

    for _f in Path("traces_logs").glob("trace*.json"):
        _f.unlink(missing_ok=True)

    run_hooks = setup_run_hooks(verbose=False, event_queue=event_queue)
    trace_id: str | None = None
    session_id: str | None = None
    last_output = None

    # ── Load email templates from static file ─────────────────────────────
    emails_db: dict[str, Any] = {}
    emails_json_path = Path("data/emails.json")
    if emails_json_path.exists():
        emails_db = json.loads(emails_json_path.read_text(encoding="utf-8")).get("emails_by_id", {})

    # ── Per-run: create new Workday candidate + ServiceNow ticket ─────────
    tmpl_candidate = scenario.get("candidate_number", "")
    tmpl_requisition = scenario.get("requisition_number", "")
    old_ticket_numbers: list[str] = scenario.get("service_desk_ticket_numbers") or []

    new_candidate_number = tmpl_candidate
    new_requisition_number = tmpl_requisition
    new_ticket_number: str | None = old_ticket_numbers[0] if old_ticket_numbers else None
    cloned_record: dict[str, Any] = {}

    if tmpl_candidate and tmpl_requisition:
        try:
            from tools.workday import create_new_candidate_record
            new_candidate_number, new_requisition_number, cloned_record = await create_new_candidate_record(
                template_candidate_number=tmpl_candidate,
                template_requisition_number=tmpl_requisition,
            )
            await broadcaster.publish({
                "type": "workday_entry_created",
                "run_mode": run_mode,
                "candidate_number": new_candidate_number,
                "requisition_number": new_requisition_number,
                "candidate_name": cloned_record.get("candidate_name", ""),
                "timestamp": datetime.datetime.now().isoformat(),
            })
        except Exception as _wde:
            print(f"[Server] Warning: failed to create Workday candidate: {_wde}")

        try:
            from tools.servicenow import create_new_scenario_ticket
            new_ticket_number = await create_new_scenario_ticket(
                candidate_number=new_candidate_number,
                requisition_number=new_requisition_number,
                candidate_name=cloned_record.get("candidate_name", ""),
                scenario_id=scenario_id,
            )
            await broadcaster.publish({
                "type": "servicenow_entry_created",
                "run_mode": run_mode,
                "ticket_number": new_ticket_number,
                "candidate_number": new_candidate_number,
                "timestamp": datetime.datetime.now().isoformat(),
            })
        except Exception as _sne:
            print(f"[Server] Warning: failed to create ServiceNow ticket: {_sne}")

    # ── Stamp emails: replace old IDs with new ones ───────────────────────
    def _stamp_email(email_ref: dict[str, Any]) -> dict[str, Any]:
        email_id = email_ref.get("email_id", "")
        full = emails_db.get(email_id)
        if full is None:
            return email_ref
        email = copy.deepcopy(full)
        if tmpl_candidate and new_candidate_number != tmpl_candidate:
            email["candidate_number"] = new_candidate_number
        if tmpl_requisition and new_requisition_number != tmpl_requisition:
            email["requisition_number"] = new_requisition_number
        if email.get("service_desk_ticket_number") and new_ticket_number:
            email["service_desk_ticket_number"] = new_ticket_number
        for field in ("subject", "body_text"):
            val = email.get(field, "")
            if isinstance(val, str):
                if tmpl_candidate and new_candidate_number != tmpl_candidate:
                    val = val.replace(tmpl_candidate, new_candidate_number)
                if tmpl_requisition and new_requisition_number != tmpl_requisition:
                    val = val.replace(tmpl_requisition, new_requisition_number)
                for old_t in old_ticket_numbers:
                    if old_t and new_ticket_number and old_t != new_ticket_number:
                        val = val.replace(old_t, new_ticket_number)
                email[field] = val
        return email

    stamped_emails = [_stamp_email(e) for e in emails]

    await broadcaster.publish({
        "type": "run_start",
        "run_mode": run_mode,
        "scenario": scenario_id,
        "email_count": len(stamped_emails),
        "candidate_number": new_candidate_number or None,
        "requisition_number": new_requisition_number or None,
        "ticket_number": new_ticket_number,
        "timestamp": datetime.datetime.now().isoformat(),
    })

    try:
        for i, email_payload in enumerate(stamped_emails):
            await broadcaster.publish({
                "type": "agent_start",
                "run_mode": run_mode,
                "agent_name": "Manager Agent",
                "stage_index": i,
                "timestamp": datetime.datetime.now().isoformat(),
            })
            pre_input    = run_hooks.total_input_tokens
            pre_output   = run_hooks.total_output_tokens
            pre_requests = run_hooks.total_requests
            last_output, run_hooks, trace_id, session_id = await run_manager(
                payload=email_payload,
                run_hooks=run_hooks,
                trace_id=trace_id,
                session_id=session_id,
                scenario_name=scenario.get("description", scenario_id),
            )
            await broadcaster.publish({
                "type": "agent_end",
                "run_mode": run_mode,
                "agent_name": "Manager Agent",
                "stage_index": i,
                "timestamp": datetime.datetime.now().isoformat(),
                "input_tokens":  run_hooks.total_input_tokens  - pre_input,
                "output_tokens": run_hooks.total_output_tokens - pre_output,
                "requests":      run_hooks.total_requests      - pre_requests,
            })

        _run_count += 1
        _last_run_at = datetime.datetime.now().isoformat()

        output_dict = last_output.model_dump() if last_output else {}
        summary = run_hooks.export_summary()
        summary_dict = summary.model_dump(mode="json")

        record: dict[str, Any] = {
            "event_id": session_id or f"run_{_run_count}",
            "timestamp": _last_run_at,
            "scenario_id": scenario_id,
            "trace_id": trace_id,
            "output": output_dict,
            "token_usage": summary_dict.get("totals"),
            "candidate_number": new_candidate_number or None,
            "requisition_number": new_requisition_number or None,
            "ticket_number": new_ticket_number,
        }
        _audit_log.append(record)

        costs = summarize_costs(summary)
        summary_dict["cost_analysis"] = {
            "agents": costs.agent_costs,
            "tools": costs.tool_costs,
            "total_agent_cost": costs.total_agent_cost,
            "total_tool_cost": costs.total_tool_cost,
            "total_cost": costs.total_cost,
        }

        await broadcaster.publish({
            "type": "run_complete",
            "run_mode": run_mode,
            "scenario": scenario_id,
            "session_id": session_id,
            "output": output_dict,
            "manager_output": output_dict,
            "timestamp": _last_run_at,
            "execution_summary": summary_dict,
            "candidate_number": new_candidate_number or None,
            "requisition_number": new_requisition_number or None,
            "ticket_number": new_ticket_number,
        })

    except asyncio.CancelledError:
        # Task cancelled via /run/stop — run_stopped event already published by the endpoint
        raise

    except (InputGuardrailTripwireTriggered, ToolInputGuardrailTripwireTriggered):
        await broadcaster.publish({
            "type": "guardrail_blocked",
            "run_mode": run_mode,
            "guardrail": "input",
            "scenario": scenario_id,
            "timestamp": datetime.datetime.now().isoformat(),
        })

    except (OutputGuardrailTripwireTriggered, ToolOutputGuardrailTripwireTriggered):
        await broadcaster.publish({
            "type": "guardrail_blocked",
            "run_mode": run_mode,
            "guardrail": "output",
            "scenario": scenario_id,
            "timestamp": datetime.datetime.now().isoformat(),
        })

    except Exception as exc:
        import sys as _sys
        tb = traceback.format_exc()
        _sys.__stderr__.write(f"\n=== RUN ERROR ===\n{tb}\n=================\n")
        _sys.__stderr__.flush()
        try:
            _log_path = Path(__file__).parent.parent / "debug_error.log"
            _log_path.write_text(tb, encoding="utf-8")
        except Exception as _write_err:
            _sys.__stderr__.write(f"LOG WRITE FAILED: {_write_err!r}\n")
            _sys.__stderr__.flush()
        await broadcaster.publish({
            "type": "run_error",
            "run_mode": run_mode,
            "scenario": scenario_id,
            "error": str(exc),
            "timestamp": datetime.datetime.now().isoformat(),
        })

    finally:
        if run_mode == "pipeline":
            _pipeline_run = None
            _pipeline_task = None
        else:
            _manual_run = None
            _manual_task = None
        await event_queue.put(None)
        await drain_task
        summary = run_hooks.export_summary()
        emit_execution_summary(summary)


@app.post("/agents/run", tags=["agents"])
async def run_scenario(body: dict[str, Any]) -> dict[str, Any]:
    global _pipeline_run, _pipeline_task, _manual_run, _manual_task

    run_mode: str = body.get("run_mode", "pipeline")
    if run_mode not in ("pipeline", "manual"):
        run_mode = "pipeline"

    if run_mode == "pipeline":
        if _pipeline_task is not None and not _pipeline_task.done():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A pipeline run is already in progress.",
            )
    else:
        if _manual_task is not None and not _manual_task.done():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A manual run is already in progress.",
            )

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
    run_id = str(uuid.uuid4())
    run_info: dict[str, Any] = {
        "run_id": run_id,
        "scenario_id": scenario_id,
        "started_at": datetime.datetime.now().isoformat(),
    }

    if run_mode == "pipeline":
        _pipeline_run = run_info
        _pipeline_task = asyncio.create_task(
            _execute_scenario(scenario_id, scenario, emails, run_mode="pipeline")
        )
    else:
        _manual_run = run_info
        _manual_task = asyncio.create_task(
            _execute_scenario(scenario_id, scenario, emails, run_mode="manual")
        )

    return {"run_id": run_id, "status": "running", "scenario_id": scenario_id, "run_mode": run_mode}


@app.get("/run/active", tags=["agents"])
async def get_active_run() -> dict[str, Any]:
    pipeline_active = _pipeline_task is not None and not _pipeline_task.done()
    manual_active = _manual_task is not None and not _manual_task.done()
    return {
        "active": pipeline_active or manual_active,
        "pipeline": {"active": pipeline_active, **(_pipeline_run or {})},
        "manual":   {"active": manual_active,   **(_manual_run   or {})},
    }


@app.post("/run/stop", tags=["agents"])
async def stop_run(body: dict[str, Any]) -> dict[str, Any]:
    global _pipeline_task, _pipeline_run, _manual_task, _manual_run

    run_mode: str = (body or {}).get("run_mode", "pipeline")
    if run_mode not in ("pipeline", "manual"):
        run_mode = "pipeline"

    if run_mode == "pipeline":
        if _pipeline_task is None or _pipeline_task.done():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active pipeline run to stop.")
        scenario_id = (_pipeline_run or {}).get("scenario_id", "unknown")
        _pipeline_task.cancel()
        _pipeline_run = None
        _pipeline_task = None
    else:
        if _manual_task is None or _manual_task.done():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active manual run to stop.")
        scenario_id = (_manual_run or {}).get("scenario_id", "unknown")
        _manual_task.cancel()
        _manual_run = None
        _manual_task = None

    await get_broadcaster().publish({
        "type": "run_stopped",
        "run_mode": run_mode,
        "scenario": scenario_id,
        "timestamp": datetime.datetime.now().isoformat(),
    })
    return {"stopped": True, "scenario_id": scenario_id, "run_mode": run_mode}
