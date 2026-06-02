"""Local Workday mock server — runs on port 5001.

Implements all endpoints expected by tools/workday.py so that setting
WORKDAY_BASE_URL=http://localhost:5001 gives full coverage, including the
candidate/recruitment endpoints that the Replit HCM API does not expose.

Start:
    uv run python scripts/workday_mock_server.py
or:
    uvicorn scripts.workday_mock_server:app --port 5001 --reload
"""

import copy
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import Body, FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.workday import (
    WORKDAY_CANDIDATE_DATA_PATH,
    _build_candidate_key,
    _build_profile_attachment,
    _build_profile_note,
    _get_candidate_record,
    _load_candidate_records_data,
    _write_json_file,
    WorkdayCandidateProfileAttachmentInput,
)

HCM_DATA_PATH = ROOT_DIR / "data" / "workday_hcm_mock.json"

app = FastAPI(title="Workday Local Mock", version="1.0.0")


# ---------------------------------------------------------------------------
# HCM data helpers — loaded once, mutated in-memory for PATCH operations
# ---------------------------------------------------------------------------


def _load_hcm() -> dict[str, Any]:
    return json.loads(HCM_DATA_PATH.read_text(encoding="utf-8"))


# In-memory mutable store for HCM data so PATCH decisions persist within a run
_hcm: dict[str, Any] = {}


def _get_hcm() -> dict[str, Any]:
    global _hcm
    if not _hcm:
        _hcm = _load_hcm()
    return _hcm


def _save_hcm() -> None:
    HCM_DATA_PATH.write_text(json.dumps(_hcm, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Candidate / Recruitment endpoints
# ---------------------------------------------------------------------------


@app.get("/api/candidates/{candidate_number}/requisitions/{requisition_number}")
async def read_candidate(candidate_number: str, requisition_number: str) -> JSONResponse:
    try:
        _, records = _load_candidate_records_data()
        record = _get_candidate_record(records, candidate_number, requisition_number)
        return JSONResponse(content=record)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/candidates/{candidate_number}/requisitions/{requisition_number}/hire")
async def move_to_hire(candidate_number: str, requisition_number: str) -> JSONResponse:
    try:
        data, records = _load_candidate_records_data()
        record = _get_candidate_record(records, candidate_number, requisition_number)
        record["lifecycle_stage"] = "Move to Hire"
        record["lifecycle_status"] = "Move to Hire"
        key = _build_candidate_key(candidate_number, requisition_number)
        data["candidate_records_by_key"][key] = record
        _write_json_file(WORKDAY_CANDIDATE_DATA_PATH, data)
        return JSONResponse(content=record)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.patch("/api/candidates/{candidate_number}/profile")
async def update_candidate_profile(
    candidate_number: str, body: dict[str, Any]
) -> JSONResponse:
    note_text: str = body.get("note_text", "")
    author: str = body.get("author", "BCI HR Workflow Agent")
    raw_attachments: list[dict[str, Any]] = body.get("attachments", [])

    data, records = _load_candidate_records_data()

    # Find all records for this candidate across requisitions and update the first match
    target_key: str | None = None
    for key, rec in records.items():
        if rec.get("candidate_number") == candidate_number:
            target_key = key
            break

    if target_key is None:
        raise HTTPException(
            status_code=404,
            detail=f"No Workday record found for candidate {candidate_number}.",
        )

    record = records[target_key]

    if note_text:
        note = _build_profile_note(author, note_text)
        record.setdefault("candidate_profile_notes", []).append(note.model_dump())

    for att in raw_attachments:
        attachment_input = WorkdayCandidateProfileAttachmentInput(
            filename=att.get("filename", ""),
            content_type=att.get("content_type"),
            summary=att.get("summary"),
        )
        attachment = _build_profile_attachment(attachment_input, author)
        record.setdefault("candidate_profile_attachments", []).append(attachment.model_dump())

    data["candidate_records_by_key"][target_key] = record
    _write_json_file(WORKDAY_CANDIDATE_DATA_PATH, data)
    return JSONResponse(content=record)


@app.post("/api/orgs")
async def create_org(body: dict[str, Any]) -> JSONResponse:
    required = ["manager_name", "job_title", "department_name", "cost_center", "office_location"]
    missing = [f for f in required if not body.get(f)]
    if missing:
        raise HTTPException(
            status_code=422,
            detail=f"Missing required fields: {', '.join(missing)}",
        )
    return JSONResponse(
        content={
            "status": "submitted",
            "manager_name": body["manager_name"],
            "job_title": body["job_title"],
            "department_name": body["department_name"],
            "cost_center": body["cost_center"],
            "office_location": body["office_location"],
            "manager_email": body.get("manager_email"),
            "message": (
                f"Supervisory org creation request submitted successfully for "
                f"{body['manager_name']} — {body['department_name']}."
            ),
        }
    )


# ---------------------------------------------------------------------------
# HCM endpoints
# ---------------------------------------------------------------------------


@app.get("/api/hcm/employees")
async def list_employees(
    q: str | None = Query(default=None),
    departmentId: str | None = Query(default=None),
    status: str | None = Query(default=None),
) -> JSONResponse:
    employees: list[dict[str, Any]] = copy.deepcopy(_get_hcm().get("employees", []))

    if q:
        q_lower = q.lower()
        employees = [
            e for e in employees
            if q_lower in e.get("firstName", "").lower()
            or q_lower in e.get("lastName", "").lower()
            or q_lower in (e.get("workEmail") or "").lower()
        ]
    if departmentId:
        employees = [
            e for e in employees
            if (e.get("department") or {}).get("id") == departmentId
        ]
    if status:
        employees = [
            e for e in employees
            if e.get("employmentStatus") == status
        ]

    return JSONResponse(content=employees)


@app.post("/api/hcm/employees")
async def create_hcm_employee(payload: dict[str, Any] = Body(...)) -> JSONResponse:
    hcm = _get_hcm()
    employees: list[dict[str, Any]] = hcm.setdefault("employees", [])
    # Idempotent: return existing if same first+last name already present
    for emp in employees:
        if (emp.get("firstName") == payload.get("firstName")
                and emp.get("lastName") == payload.get("lastName")):
            return JSONResponse(content=emp)
    employees.append(payload)
    dashboard: dict[str, Any] = hcm.setdefault("dashboard", {})
    dashboard["headcount"] = len(employees)
    dashboard["activeHeadcount"] = sum(
        1 for e in employees if e.get("employmentStatus") == "active"
    )
    _save_hcm()
    return JSONResponse(content=payload, status_code=201)


@app.get("/api/hcm/employees/{employee_id}")
async def get_employee(employee_id: str) -> JSONResponse:
    employees: list[dict[str, Any]] = _get_hcm().get("employees", [])
    for emp in employees:
        if emp.get("id") == employee_id:
            return JSONResponse(content=emp)
    raise HTTPException(status_code=404, detail=f"Employee {employee_id} not found.")


@app.get("/api/hcm/dashboard")
async def get_dashboard() -> JSONResponse:
    return JSONResponse(content=_get_hcm().get("dashboard", {}))


@app.get("/api/hcm/leave/requests")
async def list_leave_requests(
    status: str | None = Query(default=None),
    employeeId: str | None = Query(default=None),
) -> JSONResponse:
    requests: list[dict[str, Any]] = copy.deepcopy(_get_hcm().get("leave_requests", []))

    if status:
        requests = [r for r in requests if r.get("status") == status]
    if employeeId:
        requests = [r for r in requests if r.get("employeeId") == employeeId]

    return JSONResponse(content=requests)


@app.patch("/api/hcm/leave/requests/{request_id}/decision")
async def decide_leave(request_id: str, body: dict[str, Any]) -> JSONResponse:
    decision: str = body.get("decision", "")
    if decision not in ("approved", "rejected"):
        raise HTTPException(status_code=422, detail="decision must be 'approved' or 'rejected'.")

    hcm = _get_hcm()
    for req in hcm.get("leave_requests", []):
        if req.get("id") == request_id:
            req["status"] = decision
            req["approverNote"] = body.get("note")
            req["decidedAt"] = datetime.now().astimezone().isoformat(timespec="seconds")
            return JSONResponse(
                content={
                    "id": request_id,
                    "status": decision,
                    "decision": decision,
                    "note": body.get("note"),
                    "decidedAt": req["decidedAt"],
                }
            )

    raise HTTPException(status_code=404, detail=f"Leave request {request_id} not found.")


@app.get("/api/hcm/timesheets")
async def list_timesheets(
    status: str | None = Query(default=None),
    employeeId: str | None = Query(default=None),
) -> JSONResponse:
    timesheets: list[dict[str, Any]] = copy.deepcopy(_get_hcm().get("timesheets", []))

    if status:
        timesheets = [t for t in timesheets if t.get("status") == status]
    if employeeId:
        timesheets = [t for t in timesheets if t.get("employeeId") == employeeId]

    return JSONResponse(content=timesheets)


@app.patch("/api/hcm/timesheets/{timesheet_id}/decision")
async def decide_timesheet(timesheet_id: str, body: dict[str, Any]) -> JSONResponse:
    decision: str = body.get("decision", "")
    if decision not in ("approved", "rejected"):
        raise HTTPException(status_code=422, detail="decision must be 'approved' or 'rejected'.")

    hcm = _get_hcm()
    for ts in hcm.get("timesheets", []):
        if ts.get("id") == timesheet_id:
            ts["status"] = decision
            ts["approverNote"] = body.get("note")
            ts["decidedAt"] = datetime.now().astimezone().isoformat(timespec="seconds")
            return JSONResponse(
                content={
                    "id": timesheet_id,
                    "status": decision,
                    "decision": decision,
                    "note": body.get("note"),
                    "decidedAt": ts["decidedAt"],
                }
            )

    raise HTTPException(status_code=404, detail=f"Timesheet {timesheet_id} not found.")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run("scripts.workday_mock_server:app", host="0.0.0.0", port=5001, reload=True)
