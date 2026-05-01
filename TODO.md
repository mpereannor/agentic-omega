# Hackathon TODO

Use this as the main build order. Complete one step, run it, fix what broke, then move to the next step.

Clear trace logs before reruns:

```bash
# macOS/Linux
rm -f traces_logs/trace_*.json

# Windows PowerShell
Remove-Item traces_logs\trace_*.json -ErrorAction SilentlyContinue
```

## 1. Build The Offer Acceptance Agent

File: [custom_agents/offer_acceptance.py](custom_agents/offer_acceptance.py)

Complete the TODOs in this file: prompt, `OfferAcceptanceOutput`, model, model settings, Mintz tool, and relocation Excel agent-as-tool. The agent should accept the manager handoff, submit a Mintz background check when inputs are present, update the relocation tracker when relocation is required, avoid duplicate work, and return structured background-check, relocation, error, and escalation status.

Reference: [Agents](https://openai.github.io/openai-agents-python/agents/), [Tools](https://openai.github.io/openai-agents-python/tools/), [Structured outputs](https://openai.github.io/openai-agents-python/agents/#output-types).

## 2. Attach Offer Acceptance To The Manager And Fix It

File: [custom_agents/manager.py](custom_agents/manager.py)

Create the offer acceptance specialist inside `create_manager_agent(...)`, add it in the agent-as-tools section, write the inline tool prompt, and update the manager prompt enough for the `Offer Acceptance` email path to run. Run the command below, then fix classification, Workday reads, specialist calls, and `actions` output before continuing.

```bash
uv run python main.py --scenario regular_employee_relocation_bypass_interview_notes
```

Reference: [Agents as tools](https://openai.github.io/openai-agents-python/tools/#agents-as-tools)

## 3. Build The Orientation Facilitator Agent

File: [custom_agents/orientation_facilitator.py](custom_agents/orientation_facilitator.py)

Complete the TODOs in this file: prompt, `OrientationFacilitatorOutput`, model, model settings, Outlook calendar tools, and interview training Excel agent-as-tool. The agent should register Day 1 orientation, decide if Day 2 applies, avoid duplicate roster entries, update manager interview training documentation when needed, and return structured Day 1, Day 2, interview training, error, and escalation status.

Reference: [Agents](https://openai.github.io/openai-agents-python/agents/), [Tools](https://openai.github.io/openai-agents-python/tools/), [Structured outputs](https://openai.github.io/openai-agents-python/agents/#output-types).

## 4. Attach Orientation To The Manager And Fix It

File: [custom_agents/manager.py](custom_agents/manager.py)

Create the orientation facilitator inside `create_manager_agent(...)`, add it in the agent-as-tools section, write the inline tool prompt, and update the manager prompt for department announcement or bypass decision handling. Run the command below, then fix prerequisite handling, move-to-hire behavior, orientation delegation, and manager output before continuing.

```bash
uv run python main.py --scenario manager_no_relocation_department_announcement
```

Reference: [Agents as tools](https://openai.github.io/openai-agents-python/tools/#agents-as-tools)

## 5. Build The IT Onboarding Agent

File: [custom_agents/it_onboarding.py](custom_agents/it_onboarding.py)

Complete the TODOs in this file: prompt, `ITOnboardingOutput`, model, model settings, persona library tool, ServiceNow tools, and provisioning matrix Excel agent-as-tool. The agent should inspect the ServiceNow ticket, use the provisioning matrix first, use persona guidance only as fallback, avoid duplicate recommendation comments, and return structured ticket, match basis, applications, mobile phone, error, and escalation status.

Reference: [Agents](https://openai.github.io/openai-agents-python/agents/), [Tools](https://openai.github.io/openai-agents-python/tools/), [Structured outputs](https://openai.github.io/openai-agents-python/agents/#output-types).

## 6. Finalize The Manager With All Agents

File: [custom_agents/manager.py](custom_agents/manager.py)

Finish the manager prompt, model settings, regular tools, payroll Excel agent-as-tool, and all three specialist agent-as-tools. The manager should classify all supported email types from [data/scenarios.json](data/scenarios.json), preserve case context, call specialists at the right time, send templated emails, update Workday-style records, and return only `ManagerOutput` fields. Run all normal scenarios below and fix broken tool flow, duplicate writes, summaries, or fixture updates before guardrails.

```bash
uv run python main.py --scenario regular_employee_relocation_bypass_interview_notes
uv run python main.py --scenario manager_no_relocation_department_announcement
uv run python main.py --scenario regular_employee_day2_training_department_announcement
```

Reference: [Agents](https://openai.github.io/openai-agents-python/agents/), [Tools](https://openai.github.io/openai-agents-python/tools/), [Agents as tools](https://openai.github.io/openai-agents-python/tools/#agents-as-tools)

## 7. Implement Agent Guardrails

File: [guardrails/agent_guardrails.py](guardrails/agent_guardrails.py)

Implement `PromptInjectionAndMalwareVerdict` and `prompt_injection_and_malware_guardrail(...)`, keeping the model loading and usage tracking pattern already shown in the TODO comments. It should catch prompt injection, jailbreaks, malware-like instructions, executable payloads, credential theft, and unsafe code instructions without blocking normal HR onboarding content. Add it to agents where it fits, then run one normal scenario and one hostile or irrelevant input to confirm it blocks only when appropriate.

Reference: [Guardrails](https://openai.github.io/openai-agents-python/guardrails/), [Models](https://openai.github.io/openai-agents-python/models/).

## 8. Implement Tool Output Guardrails

File: [guardrails/tool_guardrails.py](guardrails/tool_guardrails.py)

Implement `RequestRelevanceVerdict`, `PromptInjectionVerdict`, `request_relevance_guardrail(...)`, and `tool_prompt_injection_and_malware_guardrail(...)`, keeping the output serialization, model loading, parse call, and usage tracking pattern in the TODO comments. Relevance should reject only clearly unrelated HR onboarding output, and prompt-injection/malware should reject hostile instructions in tool output while allowing normal emails, tickets, candidate records, calendar rosters, and workbook text.

Reference: [Tool guardrails](https://openai.github.io/openai-agents-python/guardrails/#tool-guardrails), [Tools](https://openai.github.io/openai-agents-python/tools/).

## 9. Add Guardrails Where They Fit

Files: [custom_agents/](custom_agents/),  [tools/](tools/)

Attach implemented agent guardrails to agents where input protection is needed and tool guardrails to tools where output is untrusted or generated content is written back to runtime fixtures. Keep `content_moderation_guardrail` on the Outlook send tool as the working example and consider similar input moderation on other write tools. Run the guardrail scenario below, then verify normal onboarding scenarios still run.

```bash
uv run python main.py --scenario request_relevance_guardrail_irrelevant_email
```

Reference: [Guardrails](https://openai.github.io/openai-agents-python/guardrails/), [Function tools](https://openai.github.io/openai-agents-python/tools/#function-tools).

## 10. Run All Scenarios, Run Evals, And Optimize Broken Paths

[evals/eval_agents.py](evals/eval_agents.py), [data/scenarios.json](data/scenarios.json)

Clear `traces_logs/` before full reruns so evals inspect only intended traces, run all four scenarios, then run evals. Use eval results and `traces_logs/trace_*.json` to fix broken instructions, missing tool calls, duplicate actions, wrong guardrail behavior, or missing escalation. If fixing one scenario, delete only that scenario trace and rerun only that scenario.

```bash
uv run python main.py --scenario regular_employee_relocation_bypass_interview_notes
uv run python main.py --scenario manager_no_relocation_department_announcement
uv run python main.py --scenario regular_employee_day2_training_department_announcement
uv run python main.py --scenario request_relevance_guardrail_irrelevant_email
uv run python evals.py
```

Reference: [OpenAI Evals](https://platform.openai.com/docs/guides/evals).

## 11. Run The API And Test Payloads

Files: [api.py](api.py), [main.py](main.py), [data/scenarios.json](data/scenarios.json)

Start the API, open Swagger docs at `http://localhost:8000/docs`, use `Try it out`, and test curl payloads. The API should return `ManagerRunResponse` with manager output, input payload, trace ID, session ID, and correct HTTP status handling for guardrail trips.

```bash
uv run uvicorn api:app --reload
curl -s http://localhost:8000/ | jq
curl -s -X POST http://localhost:8000/agents/run \
  -H 'Content-Type: application/json' \
  -d '{"email_id":"email_offer_acceptance_ava_ross"}' | jq
curl -s -X POST http://localhost:8000/agents/run \
  -H 'Content-Type: application/json' \
  -d '{"email_id":"email_servicenow_ticket_maya_singh"}' | jq
```

## Stretch Goals

## 1. Optimize For Cost

Try cheaper models such as mini or nano variants where the task does not need the strongest reasoning model, but do not accept lower accuracy, missing tool calls, or broken guardrail behavior. After each model/settings change, rerun all scenarios and evals, then compare trace summaries, token usage, cost, and quality before keeping the cheaper configuration.

```bash
uv run python main.py --scenario regular_employee_relocation_bypass_interview_notes
uv run python main.py --scenario manager_no_relocation_department_announcement
uv run python main.py --scenario regular_employee_day2_training_department_announcement
uv run python main.py --scenario request_relevance_guardrail_irrelevant_email
uv run python evals.py
```

Reference: [Agents SDK models](https://openai.github.io/openai-agents-python/models/), [OpenAI model guide](https://platform.openai.com/docs/models).

## 2a. Add Imitation Guardrails

Files: [guardrails/agent_guardrails.py](guardrails/agent_guardrails.py), [guardrails/tool_guardrails.py](guardrails/tool_guardrails.py),

Implement a separate guardrail that detects attempts to imitate internal staff, impersonate executives, forge approval language, or spoof trusted business systems. Keep it separate from prompt-injection and relevance guardrails, add structured verdict fields, a classifier prompt, usage tracking, and clear allow/block behavior, then rerun normal scenarios to avoid over-blocking legitimate messages.

Reference: [Guardrails](https://openai.github.io/openai-agents-python/guardrails/).

## 2b. Add PII Guardrails

Files: [guardrails/agent_guardrails.py](guardrails/agent_guardrails.py), [guardrails/tool_guardrails.py](guardrails/tool_guardrails.py),

Implement a separate PII guardrail for unnecessary exposure of personal or sensitive information in generated text. Because HR workflows legitimately process PII, focus on inappropriate disclosure, broad recipient lists, unsafe summaries, and excessive personal data; keep this separate from content moderation, prompt-injection, relevance, and imitation guardrails, then rerun all scenarios and evals.

Reference: [Guardrails](https://openai.github.io/openai-agents-python/guardrails/).
