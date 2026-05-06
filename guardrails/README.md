# Guardrails

This package defines agent-level and tool-level safety checks for the HR onboarding workflow. Guardrails are re-exported from `guardrails/__init__.py`.

## Agent-Level Guardrails

### `prompt_injection_and_malware_guardrail`

- Type: input guardrail.
- Location: `agent_guardrails.py`.
- Attached to: `Manager Agent`.
- Purpose: blocks clear prompt-injection, jailbreak, malware-style, shell, SQL, or executable-payload attempts in manager input.
- HR tolerance: does not block normal HR onboarding content such as candidate details, compensation, attachments, Workday keys, ServiceNow tickets, and email templates.
- Output: `PromptInjectionVerdict` with `is_promptinjection` and `reason`.

### `moderation_guardrail`

- Type: output guardrail.
- Location: `agent_guardrails.py`.
- Attached to: exported but not currently attached to workflow agents.
- Purpose: moderates final agent output with `omni-moderation-latest`.
- Output: moderation allowed/blocked status and category details.

### `analysis_confidence_guardrail`

- Type: output guardrail.
- Location: `agent_guardrails.py`.
- Attached to: exported but not currently attached to workflow agents.
- Purpose: blocks outputs with a `confidence` field below `CONFIDENCE_THRESHOLD`.
- Threshold: `0.7`.
- Output: confidence, threshold, status, and reason.

## Tool-Level Guardrails

### `content_moderation_guardrail`

- Type: tool input guardrail.
- Location: `tool_guardrails.py`.
- Attached to: `send_email_tool`, `send_outlook_email_tool`, `update_outlook_event_description_tool`, `add_servicenow_ticket_comment_tool`, and `update_candidate_profile_tool`.
- Purpose: moderates text before it is sent externally or persisted into runtime fixtures.
- Typical protected content: outbound email bodies, Outlook event descriptions, Workday notes, and ServiceNow comments.
- Output: moderation status, categories, flagged categories, and serialized tool arguments.

### `tool_prompt_injection_and_malware_guardrail`

- Type: tool output guardrail.
- Location: `tool_guardrails.py`.
- Attached to: `read_outlook_email_tool`, `list_servicenow_tickets_tool`, and `get_servicenow_ticket_tool`.
- Purpose: blocks prompt-injection or malware-style instructions embedded in external-looking tool output before agents act on it.
- HR tolerance: does not block normal onboarding content returned from Outlook or ServiceNow.
- Output: `PromptInjectionVerdict` with `is_promptinjection` and `reason`.

### `request_relevance_guardrail`

- Type: tool output guardrail.
- Location: `tool_guardrails.py`.
- Attached to: `read_outlook_email_tool`.
- Purpose: blocks emails that are clearly unrelated to HR onboarding.
- Allowed content: candidate processing, Workday updates, background checks, reference checks, interview notes, start dates, orientation, ServiceNow onboarding, provisioning, and approved HR templates.
- Blocked content: unrelated infrastructure changes, Terraform work, software debugging, marketing copy, random text, or unrelated personal requests.
- Output: `RequestRelevanceVerdict` with `is_relevant_request` and `reason`.

### `sql_read_only_guardrail`

- Type: tool input guardrail.
- Location: `tool_guardrails.py`.
- Attached to: exported but no current SQL tool uses it.
- Purpose: rejects mutating SQL statements before query execution.
- Blocked operations: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `TRUNCATE`, `REPLACE`, `MERGE`, `GRANT`, `REVOKE`, `EXEC`, `ATTACH`, `DETACH`, `PRAGMA`, `REINDEX`, and `VACUUM`.
- Output: allowed status and blocked keyword when applicable.

## Runtime Behavior

- `main.py` catches input, output, tool-input, and tool-output guardrail tripwire exceptions.
- CLI scenario processing stops after a guardrail trips.
- `api.py` returns `422` for input or tool-input guardrail failures.
- `api.py` returns `409` for output or tool-output guardrail failures.
- LLM-based guardrail checks add usage to the run context for telemetry.
