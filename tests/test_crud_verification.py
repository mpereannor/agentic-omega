"""CRUD verification for Workday and ServiceNow tool integrations.

Local JSON tests (TestServiceNowLocalJSON, TestWorkdayLocalJSON) run without
any external server by calling private helper functions directly, which bypasses
the @function_tool decorator and its LLM-backed guardrails.

HTTP integration tests (TestServiceNowHTTP, TestWorkdayHTTP) hit the endpoints
configured in SERVICENOW_BASE_URL / WORKDAY_BASE_URL. Run them explicitly:
    uv run pytest tests/test_crud_verification.py -v -m integration

Mock-server tests (TestWorkdayMockServer) use FastAPI TestClient to exercise
the local mock server (scripts/workday_mock_server.py) without a real port — these
run as part of the standard test suite with no external dependencies.
"""
import asyncio
import os

import pytest
from fastapi.testclient import TestClient

from tools.servicenow import (
    SERVICENOW_TICKETS_DATA_PATH,
    _build_comment,
    _http_add_comment,
    _http_create_ticket,
    _http_get_ticket,
    _http_list_tickets,
    _load_tickets_data,
    _normalize_ticket_record,
    _write_json_file as _sn_write,
)
from tools.workday import (
    WORKDAY_CANDIDATE_DATA_PATH,
    _build_profile_note,
    _get_candidate_record,
    _http_create_org,
    _http_decide_leave,
    _http_decide_timesheet,
    _http_get_dashboard,
    _http_get_employee,
    _http_list_leave_requests,
    _http_list_timesheets,
    _http_move_to_hire,
    _http_read_candidate,
    _http_search_employees,
    _http_update_profile,
    _load_candidate_records_data,
    _normalize_candidate_record,
    _write_json_file as _wd_write,
    WorkdayOrgCreationRequest,
)
from scripts.workday_mock_server import app as _mock_app

_CANDIDATE = "C-2026-1001"
_REQUISITION = "REQ-2026-4101"

# Captured at import time (after load_dotenv() fires via guardrails import).
_SN_URL = os.environ.get("SERVICENOW_BASE_URL", "").strip()
_WD_URL = os.environ.get("WORKDAY_BASE_URL", "").strip()


# ---------------------------------------------------------------------------
# Shared fixture: backup runtime JSON files before tests, restore after.
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module", autouse=True)
def backup_restore_runtime():
    sn_backup = SERVICENOW_TICKETS_DATA_PATH.read_text(encoding="utf-8")
    wd_backup = WORKDAY_CANDIDATE_DATA_PATH.read_text(encoding="utf-8")
    yield
    SERVICENOW_TICKETS_DATA_PATH.write_text(sn_backup, encoding="utf-8")
    WORKDAY_CANDIDATE_DATA_PATH.write_text(wd_backup, encoding="utf-8")


# ---------------------------------------------------------------------------
# ServiceNow — local JSON CRUD
# ---------------------------------------------------------------------------


class TestServiceNowLocalJSON:
    """Tests against the local runtime JSON file; no HTTP server required."""

    @pytest.fixture(autouse=True)
    def force_local_mode(self, monkeypatch):
        monkeypatch.setenv("SERVICENOW_BASE_URL", "")

    # READ — list
    def test_read_list(self):
        _, tickets = _load_tickets_data()
        assert len(tickets) >= 1
        assert "RITM026001" in tickets

    # READ — single record
    def test_read_single(self):
        _, tickets = _load_tickets_data()
        record = _normalize_ticket_record(tickets["RITM026001"])
        assert record.ticket_number == "RITM026001"
        assert record.candidate_number == _CANDIDATE
        assert record.requisition_number == _REQUISITION

    # CREATE — new ticket written to JSON
    def test_create(self):
        data, tickets = _load_tickets_data()
        existing_nums = [
            int(k[4:])
            for k in tickets
            if k.startswith("RITM") and k[4:].isdigit()
        ]
        new_number = f"RITM{max(existing_nums, default=0) + 1:07d}"
        tickets[new_number] = {
            "ticket_number": new_number,
            "scenario_id": "crud_verification",
            "candidate_number": "C-2026-VERIFY",
            "requisition_number": "REQ-2026-VERIFY",
            "opened_at": "2026-05-13T10:00:00-07:00",
            "state": "open",
            "request_type": "it_access_request",
            "short_description": "CRUD verification test ticket",
            "description": "Created by test_crud_verification.py",
            "assignment_group": "IT Onboarding",
            "requested_for": {"name": "Verify User", "email": None},
            "requester": {"name": "BCI IT Onboarding Agent", "email": "hroperations@bci.ca"},
            "current_comments": [],
            "existing_recommendation_block": None,
        }
        _sn_write(SERVICENOW_TICKETS_DATA_PATH, data)

        _, reloaded = _load_tickets_data()
        assert new_number in reloaded
        created = _normalize_ticket_record(reloaded[new_number])
        assert created.candidate_number == "C-2026-VERIFY"

    # UPDATE — append comment to existing ticket
    def test_update_comment(self):
        data, tickets = _load_tickets_data()
        comment = _build_comment("Verify Author", "CRUD verification comment")
        tickets["RITM026001"].setdefault("current_comments", []).append(
            comment.model_dump()
        )
        _sn_write(SERVICENOW_TICKETS_DATA_PATH, data)

        _, reloaded = _load_tickets_data()
        record = _normalize_ticket_record(reloaded["RITM026001"])
        assert any(c.text == "CRUD verification comment" for c in record.current_comments)


# ---------------------------------------------------------------------------
# Workday — local JSON CRUD
# ---------------------------------------------------------------------------


class TestWorkdayLocalJSON:
    """Tests against the local runtime JSON file; no HTTP server required."""

    @pytest.fixture(autouse=True)
    def force_local_mode(self, monkeypatch):
        monkeypatch.setenv("WORKDAY_BASE_URL", "")

    # READ — candidate record
    def test_read_candidate(self):
        _, records = _load_candidate_records_data()
        raw = _get_candidate_record(records, _CANDIDATE, _REQUISITION)
        candidate = _normalize_candidate_record(raw)
        assert candidate.candidate_number == _CANDIDATE
        assert candidate.requisition_number == _REQUISITION
        assert candidate.first_name == "Ava"

    # CREATE — org creation is mock-only in local mode (no file write); validates model
    def test_create_org_mock(self):
        result = WorkdayOrgCreationRequest(
            status="submitted",
            manager_name="Verify Manager",
            job_title="Verify Director",
            department_name="Verify Department",
            cost_center="VFY-001",
            office_location="Verify City, BC",
            manager_email="verify.manager@bci.ca",
            message="Supervisory org creation request submitted successfully.",
        )
        assert result.status == "submitted"
        assert result.manager_name == "Verify Manager"

    # UPDATE — move candidate to hire stage
    def test_update_move_to_hire(self):
        data, records = _load_candidate_records_data()
        candidate_data = _get_candidate_record(records, _CANDIDATE, _REQUISITION)
        candidate_data["lifecycle_stage"] = "Move to Hire"
        candidate_data["lifecycle_status"] = "Move to Hire"
        _wd_write(WORKDAY_CANDIDATE_DATA_PATH, data)

        _, reloaded = _load_candidate_records_data()
        raw = _get_candidate_record(reloaded, _CANDIDATE, _REQUISITION)
        candidate = _normalize_candidate_record(raw)
        assert candidate.lifecycle_stage == "Move to Hire"
        assert candidate.lifecycle_status == "Move to Hire"

    # UPDATE — append profile note
    def test_update_profile_note(self):
        data, records = _load_candidate_records_data()
        candidate_data = _get_candidate_record(records, _CANDIDATE, _REQUISITION)
        note = _build_profile_note("Verify Author", "CRUD verification profile note")
        candidate_data.setdefault("candidate_profile_notes", []).append(
            note.model_dump()
        )
        _wd_write(WORKDAY_CANDIDATE_DATA_PATH, data)

        _, reloaded = _load_candidate_records_data()
        raw = _get_candidate_record(reloaded, _CANDIDATE, _REQUISITION)
        candidate = _normalize_candidate_record(raw)
        assert any(
            n.text == "CRUD verification profile note"
            for n in candidate.candidate_profile_notes
        )


# ---------------------------------------------------------------------------
# ServiceNow — HTTP integration (requires SERVICENOW_BASE_URL to be reachable)
# ---------------------------------------------------------------------------


@pytest.mark.integration
@pytest.mark.skipif(not _SN_URL, reason="SERVICENOW_BASE_URL not configured")
class TestServiceNowHTTP:
    """End-to-end CRUD against the live Replit mock API."""

    # READ — list (may be empty on a fresh server; just verify shape)
    def test_http_read_list(self):
        tickets = asyncio.run(_http_list_tickets())
        assert isinstance(tickets, list)

    # CREATE + READ — create a ticket then read it back by its UUID
    def test_http_create_and_read(self):
        payload = {
            "short_description": "CRUD verification — HTTP create/read",
            "description": "Created by test_crud_verification.py",
        }
        created = asyncio.run(_http_create_ticket(payload))
        assert "ticket_number" in created
        ticket_id = created["ticket_number"]

        ticket = asyncio.run(_http_get_ticket(ticket_id))
        assert ticket["ticket_number"] == ticket_id

    # UPDATE — create a ticket then append a comment
    def test_http_update_comment(self):
        payload = {
            "short_description": "CRUD verification — HTTP update",
            "description": "Created by test_crud_verification.py",
        }
        created = asyncio.run(_http_create_ticket(payload))
        ticket_id = created["ticket_number"]
        asyncio.run(
            _http_add_comment(ticket_id, "Verify Author", "CRUD HTTP verification comment")
        )


# ---------------------------------------------------------------------------
# Workday — HTTP integration (requires WORKDAY_BASE_URL to be reachable)
# ---------------------------------------------------------------------------


@pytest.mark.integration
@pytest.mark.skipif(not _WD_URL, reason="WORKDAY_BASE_URL not configured")
class TestWorkdayHTTP:
    """End-to-end CRUD against the live Workday HCM mock API (localhost:3001).

    The server has full HCM data (employees, leave, timesheets) but does not
    expose the /api/candidates recruiting endpoints — those are covered by the
    local JSON tests above.
    """

    # READ — dashboard KPIs
    def test_http_read_dashboard(self):
        result = asyncio.run(_http_get_dashboard())
        assert isinstance(result, dict)
        assert "kpis" in result or "headcount" in result

    # READ — employee search and single-employee fetch
    def test_http_read_employees_and_single(self):
        employees = asyncio.run(_http_search_employees())
        assert isinstance(employees, list)
        assert len(employees) > 0
        employee_id = employees[0]["id"]
        single = asyncio.run(_http_get_employee(employee_id))
        assert isinstance(single, dict)
        assert single.get("id") == employee_id

    # UPDATE — approve a pending leave request
    def test_http_update_leave_decision(self):
        leaves = asyncio.run(_http_list_leave_requests(status="pending"))
        assert isinstance(leaves, list), "No pending leave requests on server"
        assert len(leaves) > 0, "No pending leave requests available to approve"
        leave_id = leaves[0]["id"]
        result = asyncio.run(_http_decide_leave(leave_id, "approved", "CRUD HTTP verification"))
        assert isinstance(result, dict)

    # UPDATE — approve a pending timesheet
    def test_http_update_timesheet_decision(self):
        timesheets = asyncio.run(_http_list_timesheets(status="submitted"))
        assert isinstance(timesheets, list)
        assert len(timesheets) > 0, "No submitted timesheets available to approve"
        timesheet_id = timesheets[0]["id"]
        result = asyncio.run(_http_decide_timesheet(timesheet_id, "approved", "CRUD HTTP verification"))
        assert isinstance(result, dict)

    # CREATE — org creation
    def test_http_create_org(self):
        payload = {
            "manager_name": "Verify Manager",
            "job_title": "Verify Director",
            "department_name": "Verify Department",
            "cost_center": "VFY-001",
            "office_location": "Verify City, BC",
            "manager_email": "verify.manager@bci.ca",
        }
        result = asyncio.run(_http_create_org(payload))
        assert isinstance(result, dict)
        assert result.get("status") == "submitted"

    # READ — candidate record via HTTP
    def test_http_read_candidate(self):
        result = asyncio.run(_http_read_candidate(_CANDIDATE, _REQUISITION))
        assert isinstance(result, dict)
        assert result.get("candidate_number") == _CANDIDATE
        assert result.get("requisition_number") == _REQUISITION

    # UPDATE — move candidate to hire via HTTP
    def test_http_move_to_hire(self):
        result = asyncio.run(_http_move_to_hire(_CANDIDATE, _REQUISITION))
        assert isinstance(result, dict)
        assert result.get("lifecycle_stage") == "Move to Hire"
        assert result.get("lifecycle_status") == "Move to Hire"

    # UPDATE — append profile note via HTTP
    def test_http_update_profile_note(self):
        result = asyncio.run(
            _http_update_profile(
                _CANDIDATE, _REQUISITION, "HTTP CRUD test note", "Verify Author", []
            )
        )
        assert isinstance(result, dict)
        notes = result.get("candidate_profile_notes", [])
        assert any("HTTP CRUD test note" in n.get("text", "") for n in notes)


# ---------------------------------------------------------------------------
# Workday mock server — TestClient (no external server required)
# ---------------------------------------------------------------------------


class TestWorkdayMockServer:
    """Exercises every endpoint in scripts/workday_mock_server.py via TestClient.

    These tests run as part of the standard suite without needing a live port.
    They prove the candidate/recruitment endpoints that were previously missing
    from the Replit HCM server are now fully implemented and functional.
    """

    @pytest.fixture(autouse=True)
    def client(self):
        with TestClient(_mock_app) as c:
            self._client = c
            yield c

    # --- Candidate endpoints ---

    def test_read_candidate(self):
        r = self._client.get(
            f"/api/candidates/{_CANDIDATE}/requisitions/{_REQUISITION}"
        )
        assert r.status_code == 200
        body = r.json()
        assert body["candidate_number"] == _CANDIDATE
        assert body["requisition_number"] == _REQUISITION

    def test_read_candidate_not_found(self):
        r = self._client.get("/api/candidates/C-XXXX/requisitions/REQ-XXXX")
        assert r.status_code == 404

    def test_move_to_hire(self):
        r = self._client.post(
            f"/api/candidates/{_CANDIDATE}/requisitions/{_REQUISITION}/hire"
        )
        assert r.status_code == 200
        body = r.json()
        assert body["lifecycle_stage"] == "Move to Hire"
        assert body["lifecycle_status"] == "Move to Hire"

    def test_update_profile_note(self):
        r = self._client.patch(
            f"/api/candidates/{_CANDIDATE}/profile",
            json={"note_text": "TestClient CRUD note", "author": "Pytest", "attachments": []},
        )
        assert r.status_code == 200
        notes = r.json().get("candidate_profile_notes", [])
        assert any("TestClient CRUD note" in n.get("text", "") for n in notes)

    def test_update_profile_with_attachment(self):
        r = self._client.patch(
            f"/api/candidates/{_CANDIDATE}/profile",
            json={
                "note_text": "Note with attachment",
                "author": "Pytest",
                "attachments": [
                    {"filename": "test.pdf", "content_type": "application/pdf", "summary": "Test doc"}
                ],
            },
        )
        assert r.status_code == 200
        attachments = r.json().get("candidate_profile_attachments", [])
        assert any(a.get("filename") == "test.pdf" for a in attachments)

    def test_create_org(self):
        r = self._client.post(
            "/api/orgs",
            json={
                "manager_name": "Test Manager",
                "job_title": "Test Director",
                "department_name": "Test Department",
                "cost_center": "TST-001",
                "office_location": "Victoria, BC",
                "manager_email": "test.manager@bci.ca",
            },
        )
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "submitted"
        assert body["manager_name"] == "Test Manager"

    def test_create_org_missing_fields(self):
        r = self._client.post("/api/orgs", json={"manager_name": "Only Name"})
        assert r.status_code == 422

    # --- HCM endpoints ---

    def test_list_employees(self):
        r = self._client.get("/api/hcm/employees")
        assert r.status_code == 200
        employees = r.json()
        assert isinstance(employees, list)
        assert len(employees) >= 1

    def test_list_employees_filter_by_status(self):
        r = self._client.get("/api/hcm/employees", params={"status": "active"})
        assert r.status_code == 200
        employees = r.json()
        assert all(e["employmentStatus"] == "active" for e in employees)

    def test_get_employee(self):
        emp_id = self._client.get("/api/hcm/employees").json()[0]["id"]
        r = self._client.get(f"/api/hcm/employees/{emp_id}")
        assert r.status_code == 200
        assert r.json()["id"] == emp_id

    def test_get_employee_not_found(self):
        r = self._client.get("/api/hcm/employees/nonexistent-id")
        assert r.status_code == 404

    def test_dashboard(self):
        r = self._client.get("/api/hcm/dashboard")
        assert r.status_code == 200
        body = r.json()
        assert "kpis" in body

    def test_list_leave_requests(self):
        r = self._client.get("/api/hcm/leave/requests")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_decide_leave(self):
        leaves = self._client.get(
            "/api/hcm/leave/requests", params={"status": "pending"}
        ).json()
        assert len(leaves) >= 1, "Need at least one pending leave request in fixture"
        leave_id = leaves[0]["id"]
        r = self._client.patch(
            f"/api/hcm/leave/requests/{leave_id}/decision",
            json={"decision": "approved", "note": "TestClient approval"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "approved"
        assert body["decision"] == "approved"

    def test_list_timesheets(self):
        r = self._client.get("/api/hcm/timesheets")
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_decide_timesheet(self):
        sheets = self._client.get(
            "/api/hcm/timesheets", params={"status": "submitted"}
        ).json()
        assert len(sheets) >= 1, "Need at least one submitted timesheet in fixture"
        ts_id = sheets[0]["id"]
        r = self._client.patch(
            f"/api/hcm/timesheets/{ts_id}/decision",
            json={"decision": "approved", "note": "TestClient approval"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["status"] == "approved"
