# Guardrails

This package defines reusable agent-level and tool-level safety checks for the HR onboarding workflow. Guardrails are re-exported from `guardrails/__init__.py`.

## Agent Guardrails

### `prompt_injection_and_malware_guardrail`

- Type: input guardrail.
- Location: `agent_guardrails.py`.
- Capability: detects prompt-injection, jailbreak, malware-style, shell, SQL, or executable-payload attempts in agent input.
- HR tolerance: should allow normal HR onboarding content such as candidate details, compensation, attachments, Workday keys, ServiceNow tickets, calendar details, and email templates.
- Exercise status: scaffolded for students to implement the classifier prompt and structured verdict.

### `moderation_guardrail`

- Type: output guardrail.
- Location: `agent_guardrails.py`.
- Capability: moderates final agent output with `omni-moderation-latest`.
- Output: allowed or blocked status, moderation flag, and category details.

### `analysis_confidence_guardrail`

- Type: output guardrail.
- Location: `agent_guardrails.py`.
- Capability: blocks outputs with a `confidence` field below `CONFIDENCE_THRESHOLD`.
- Threshold: `0.7`.
- Output: confidence, threshold, status, and reason.

## Tool Guardrails

### `content_moderation_guardrail`

- Type: tool input guardrail.
- Location: `tool_guardrails.py`.
- Capability: moderates generated tool input before content is sent or persisted.
- Typical protected content: outbound email bodies, event descriptions, profile notes, ticket comments, and other generated text.
- Output: moderation status, categories, flagged categories, and serialized tool arguments.
- Exercise note: this is the working example guardrail.

### `tool_prompt_injection_and_malware_guardrail`

- Type: tool output guardrail.
- Location: `tool_guardrails.py`.
- Capability: detects prompt-injection or malware-style instructions embedded in tool output before an agent reasons over it.
- HR tolerance: should allow normal onboarding content returned from email, ticket, calendar, workbook, or HR record tools.
- Exercise status: scaffolded for students to implement the classifier prompt and structured verdict.

### `request_relevance_guardrail`

- Type: tool output guardrail.
- Location: `tool_guardrails.py`.
- Capability: detects whether tool output is relevant to HR onboarding.
- Relevant content: candidate processing, Workday updates, background checks, reference checks, interview notes, start dates, orientation, ServiceNow onboarding, provisioning, and approved HR templates.
- Irrelevant content: unrelated infrastructure work, software debugging, marketing copy, random text, or unrelated personal requests.
- Exercise status: scaffolded for students to implement the classifier prompt and structured verdict.

### `sql_read_only_guardrail`

- Type: tool input guardrail.
- Location: `tool_guardrails.py`.
- Capability: rejects mutating SQL statements before query execution.
- Blocked operations: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `TRUNCATE`, `REPLACE`, `MERGE`, `GRANT`, `REVOKE`, `EXEC`, `ATTACH`, `DETACH`, `PRAGMA`, `REINDEX`, and `VACUUM`.
- Output: allowed status and blocked keyword when applicable.

## Runtime Behavior

- `main.py` catches input, output, tool-input, and tool-output guardrail tripwire exceptions.
- CLI scenario processing stops after a guardrail trips.
- `api.py` returns `422` for input or tool-input guardrail failures.
- `api.py` returns `409` for output or tool-output guardrail failures.
- LLM-based guardrail checks add usage to the run context for telemetry.
