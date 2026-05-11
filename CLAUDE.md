# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This is the **AI Sentinel** project — a multi-agent observability and governance platform for BCI's AI tool stack. Phase 1 monitors the Anthropic API and OpenAI API using the **OpenAI Agents SDK** in Python. All external calls use **mock data** — no live outbound calls. A FastAPI server exposes audit and status endpoints.

## Commands

```bash
# Install dependencies (uses uv, not pip)
uv sync

# Run demo scenarios
uv run python main.py --scenario outage --platform anthropic
uv run python main.py --scenario cost_spike --platform openai
uv run python main.py --scenario key_expiry --platform anthropic
uv run python main.py --scenario normal --platform both
uv run python main.py --report daily

# PolicyAdvisor — governance config review and updates
uv run python main.py --policy-review
uv run python main.py --policy-review --policy-params '{"thresholds": {"cost_spike_pct": 20.0, "key_expiry_days": 7}}'

# Start FastAPI audit server (docs at http://localhost:8000/docs)
uv run python main.py --api

# Query audit endpoints
curl http://localhost:8000/audit?platform=anthropic
curl http://localhost:8000/status
curl http://localhost:8000/agents

# Run tests
uv run pytest tests/ -v
```

## Architecture

**Five-layer design:**

1. **Source Platforms** — Anthropic API, OpenAI API (mock data only in `mock_data/`)
2. **Adapters** — `AnthropicAdapter`, `OpenAIAdapter` both implement `BaseAdapter`; adding a new platform = new subclass, zero agent changes
3. **Specialist Agents** — 7 agents with distinct responsibilities and fixed tool sets
4. **Orchestrator** — `sentinel_agents/orchestrator.py` coordinates the pipeline sequentially via `Runner.run()`
5. **Outputs** — Slack alerts (mock console), HTML email reports, FastAPI audit log

**Event pipeline:**

```
Event path:   Ingester → Detector → [if alert] Analyst → Governor → [if approved] Executor → Recorder
Scheduled:    Reporter (cron, independent of event path)
```

Both paths share a singleton `EventStore` (`store/event_store.py`). The Orchestrator uses the SDK's sequential handoff pattern — not a manager pattern — so every agent name, tool call, and output is visible in SDK traces.

### Agent Summary

| Agent | Trigger | Tools |
|---|---|---|
| Ingester | Continuous | poll_usage_api, fetch_billing_snapshot, normalise_schema, write_event_store |
| Detector | Event | check_status_page, evaluate_cost_threshold, detect_usage_anomaly, detect_license_expiry, classify_alert_type |
| Analyst | Event | query_usage_history, correlate_incident_signals, classify_severity, generate_analysis_summary |
| Governor | Event | policy_engine_check, check_key_expiry, request_human_approval, log_governance_decision |
| Executor | Event | rotate_api_key, post_slack_alert, freeze_budget_flag, confirm_action_result |
| Reporter | Scheduled | aggregate_period_data, compute_cost_summary, render_report_html, send_email_report |
| Recorder | Continuous | append_audit_log, expose_log_api |
| Manager | On-demand | run_pipeline_tool, run_report_tool |
| PolicyAdvisor | On-demand | read_policy_config, validate_policy_update, write_policy_config, log_policy_change |
| Consolidator | On-demand | aggregate_all_results, render_consolidated_html, send_consolidated_report |

### Key Files

| Purpose | File |
|---|---|
| CLI entry point | `main.py` |
| Agent definitions | `sentinel_agents/` |
| Agent pipeline orchestration | `sentinel_agents/orchestrator.py` |
| All Pydantic models | `models/events.py` |
| Deterministic policy engine | `tools/governance.py` |
| Execution tools (mock) | `tools/execution.py` |
| In-memory event store | `store/event_store.py` |
| Adapter base class | `adapters/base.py` |
| FastAPI server | `api/server.py` |
| Governance rules | `config/policy.yaml` |
| Mock platform data | `mock_data/` |
| Test suite | `tests/` |

### Naming Note

Agent files live in `sentinel_agents/` (not `agents/`) because the openai-agents SDK installs as the `agents` package. Using `agents/` as a directory name would shadow the SDK and cause circular import errors.

## Critical Rules

**`tools/governance.py:policy_engine_check()` must remain deterministic Python — never an LLM call.** This is the system's trust boundary. LLMs classify (Analyst Agent produces severity + summary); rules decide (Governor Agent evaluates deterministic policy). This separation must be preserved.

**All platform-specific logic lives in the adapter, never in agent code.** Agents call generic tools like `poll_usage_api(platform='anthropic')` — the tool routes to the correct adapter internally.

**Never add tools to an agent outside its defined set.** Cross-agent tool access breaks separation of concerns.

**`tests/conftest.py` sets `OPENAI_API_KEY=sk-test-placeholder` so the HR guardrails module can initialise its `OpenAI()` client without a real key.** Tests never call `Runner.run()`, so no real API call is made.

## Governance Policy (`config/policy.yaml`)

| Rule | Severity | Action | Decision |
|---|---|---|---|
| p0_human_required | P0 | rotate_api_key, freeze_budget | ESCALATE |
| p1_budget_auto_freeze | P1 | freeze_budget | APPROVE |
| key_rotation_auto | P2, P3 | rotate_api_key | ESCALATE |
| notifications_always_approved | Any | post_slack_alert | APPROVE |
| default_escalate | Any | Unmatched | ESCALATE |

## Detection Thresholds

- Cost spike: `>15%` delta vs prior billing period (`prior_period_cost_usd` in billing JSON)
- Usage anomaly: leave-one-out z-score `>2.5` vs rolling snapshot mean
- Key expiry warning: `≤14 days` remaining (`≤7 days` = P2, `8–14 days` = P3)

## Mock Data & Injected Anomalies

All platform data lives in `mock_data/` — no real API calls are ever made.

- `anthropic_usage.json` snapshot index 2 (10:00 UTC): 920,000 input tokens (~8× normal) → z-score 235.5, triggers usage anomaly
- `anthropic_usage.json` api_keys[0] `key_ant_001`: expires 2026-05-10 (4 days) → triggers key rotation
- `anthropic_status.json` scenario `outage`: major_outage on Claude API and all model tiers
- `openai_billing.json`: current period $847.23 vs prior $713.45 → 18.8% delta, triggers cost spike
- `openai_status.json` scenario `outage`: major_outage on GPT-4o and GPT-4o-mini

## Module Build Status

| Module | Status | Files |
|---|---|---|
| 1 — Foundation | Done | `models/`, `store/`, `adapters/`, `mock_data/`, `config/` |
| 2 — Tool layer | Done | `tools/ingestion.py`, `tools/detection.py`, `tools/analysis.py`, `tools/governance.py` |
| 3 — Core agents | Done | `sentinel_agents/ingester.py`, `detector.py`, `analyst.py` |
| 4 — Decision agents | Done | `sentinel_agents/governor.py`, `executor.py`, `tools/execution.py` |
| 5 — Support + Orchestrator | Done | `sentinel_agents/reporter.py`, `recorder.py`, `orchestrator.py` |
| 6 — Entrypoints + Tests | Done | `main.py`, `api/server.py`, `tests/test_module6.py` |

## Scope Constraints (Phase 1)

Do NOT add: database, FastAPI authentication, real Slack/email, frontend UI, platforms beyond Anthropic and OpenAI, streaming/websockets, LangChain/CrewAI. In-memory `EventStore` only. OpenAI Agents SDK only.

## Definition of Done

- `uv run python main.py --scenario outage --platform anthropic` runs end-to-end without errors
- `uv run python main.py --scenario cost_spike --platform openai` runs end-to-end without errors
- `uv run python main.py --scenario key_expiry --platform anthropic` triggers key rotation
- `uv run python main.py --report daily` produces HTML report output
- `uv run python main.py --api` starts FastAPI; `/audit`, `/status`, `/agents` all return valid JSON
- `uv run pytest tests/ -v` — all tests pass
- SDK tracing shows agent handoffs in terminal output
- No real API calls made
