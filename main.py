import sys, os

# Propagate UTF-8 mode to StatReload child processes (inherited at subprocess startup)
os.environ["PYTHONUTF8"] = "1"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import argparse
import asyncio
import json
import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from agents import Runner, SQLiteSession, trace
from agents.exceptions import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    ToolInputGuardrailTripwireTriggered,
    ToolOutputGuardrailTripwireTriggered,
)
from utils import (
    TelemetryRunHook,
    emit_execution_summary,
    setup_run_hooks,
    setup_tracing,
)


AGENT_MAX_TURNS = 25
load_dotenv(override=True)

from custom_agents import ManagerOutput, create_manager_agent


async def run_manager(
    payload: dict[str, Any],
    run_hooks: TelemetryRunHook | None = None,
    trace_id: str | None = None,
    session_id: str | None = None,
    scenario_name: str | None = None,
) -> tuple[ManagerOutput, TelemetryRunHook, str, str]:
    run_hooks = run_hooks or setup_run_hooks(verbose=False)
    session_id = session_id or uuid.uuid4().hex
    if trace_id is None:
        trace_id, _ = setup_tracing()

    session = SQLiteSession(session_id=session_id)
    workflow_name = (
        f"HR Workflow- {scenario_name}" if scenario_name else "HR Workflow Workflow"
    )

    print("[Run] Payload: provided JSON")
    print(f"[Run] Workflow name: {workflow_name}")
    print(f"[Run] Session: {session.session_id}")
    print("[Run] Dispatching to Manager agent...\n")

    manager_agent = create_manager_agent(hooks=run_hooks)

    with trace(workflow_name=workflow_name, trace_id=trace_id):
        result = await Runner().run(
            starting_agent=manager_agent,
            input=json.dumps(payload),
            hooks=run_hooks,
            session=session,
            max_turns=AGENT_MAX_TURNS,
        )

    output: ManagerOutput = result.final_output
    print("Manager summary:")
    print(f"  summary  : {output.summary or 'n/a'}")
    print(f"  status   : {output.status}")
    print(f"  email    : {output.email_type or 'n/a'}")
    print(f"  actions  : {', '.join(output.actions) if output.actions else 'n/a'}")
    print(f"  gaps     : {', '.join(output.gaps) if output.gaps else 'n/a'}")
    print(f"  escalate : {output.escalation_summary or 'n/a'}")

    return output, run_hooks, trace_id, session_id


async def run_manager_inputs(
    inputs: list[dict[str, Any]], scenario: str | None = None
) -> None:
    for _f in Path("traces_logs").glob("trace*.json"):
        _f.unlink(missing_ok=True)

    run_hooks = setup_run_hooks(verbose=False)
    trace_id: str | None = None
    session_id: str | None = None
    scenario_name = scenario.replace("_", " ").title() if scenario else None

    for index, payload in enumerate(inputs, start=1):
        print(f"[Run] Input {index}/{len(inputs)}")
        try:
            _output, run_hooks, trace_id, session_id = await run_manager(
                payload=payload,
                run_hooks=run_hooks,
                trace_id=trace_id,
                session_id=session_id,
                scenario_name=scenario_name,
            )
        except (
            InputGuardrailTripwireTriggered,
            OutputGuardrailTripwireTriggered,
            ToolInputGuardrailTripwireTriggered,
            ToolOutputGuardrailTripwireTriggered,
        ) as exc:
            if isinstance(
                exc,
                (InputGuardrailTripwireTriggered, OutputGuardrailTripwireTriggered),
            ):
                guardrail_name = exc.guardrail_result.guardrail.get_name()
                output_info = exc.guardrail_result.output.output_info
            else:
                guardrail_name = exc.guardrail.get_name()
                output_info = exc.output.output_info

            print(
                "[Guardrail] Guardrail triggered: "
                f"type={exc.__class__.__name__}, "
                f"guardrail={guardrail_name}, "
                f"output_info={json.dumps(output_info, default=str)}, "
                f"error={exc}"
            )
            break

    summary = run_hooks.export_summary()
    emit_execution_summary(summary)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the HR Manager workflow."
    )
    parser.add_argument(
        "--payload",
        default=None,
        help="Path to the JSON payload (overrides --scenario).",
    )
    parser.add_argument(
        "--scenario",
        default="regular_employee_relocation_bypass_interview_notes",
        help="Scenario ID from scenarios.json to run.",
    )
    parser.add_argument(
        "--api",
        action="store_true",
        help="Start the FastAPI server on http://localhost:8000",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Restore runtime data fixtures to their initial state before running.",
    )
    args = parser.parse_args()

    if args.reset:
        from scripts.reset_runtime_data import restore_runtime_data
        restore_runtime_data()
        print("[Reset] Runtime data restored to initial fixtures.")

    if args.api:
        import uvicorn
        uvicorn.run("api.server:app", host="0.0.0.0", port=8000, reload=True)
        return

    if args.payload:
        payload_path = Path(args.payload)
        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        run_hooks = setup_run_hooks(verbose=False)
        try:
            _output, run_hooks, _trace_id, _session_id = asyncio.run(
                run_manager(payload, run_hooks=run_hooks, scenario_name="Payload")
            )
        finally:
            summary = run_hooks.export_summary()
            emit_execution_summary(summary)
        return

    # Load scenarios from data/scenarios.json.
    try:
        with open("data/scenarios.json", "r", encoding="utf-8") as f:
            scenarios_data = json.load(f)
            scenarios = {s["id"]: s for s in scenarios_data["scenarios"]}
    except FileNotFoundError:
        print("Error: data/scenarios.json not found.")
        return

    if args.scenario not in scenarios:
        print(
            f"Error: Scenario '{args.scenario}' not found. Available: {', '.join(scenarios.keys())}"
        )
        return

    scenario = scenarios[args.scenario]
    print(f"[Run] Loading scenario: {scenario['id']} ({scenario['description']})")

    emails = scenario.get("emails")
    if not isinstance(emails, list) or not emails:
        print(f"Error: Scenario '{scenario['id']}' has no emails to run.")
        return

    asyncio.run(run_manager_inputs(emails, scenario["id"]))


if __name__ == "__main__":
    main()
