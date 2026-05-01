import json
import re
from typing import Annotated, Any

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field


from agents import (
    Model,
    Usage,
    tool_input_guardrail,
    tool_output_guardrail,
    ToolGuardrailFunctionOutput,
    ToolInputGuardrailData,
    ToolOutputGuardrailData,
)
from agents.tracing import guardrail_span

load_dotenv()
client = OpenAI()

# TODO: Complete the tool-level guardrail exercise.
# Expected work in this file:
# - Keep content_moderation_guardrail as the working example.
# - Implement request_relevance_guardrail for tool outputs that should stay within
#   HR onboarding scope.
# - Implement tool_prompt_injection_and_malware_guardrail for tool outputs that
#   may contain untrusted email, ticket, calendar, workbook, or attachment text.
# - Add completed tool guardrails to any tools that need this protection.


def _get_agent_model(data: ToolInputGuardrailData | ToolOutputGuardrailData) -> str | Model:
    model = data.agent.model
    if not model:
        raise ValueError("Agent model is required for tool guardrail LLM checks.")
    return model


def _add_response_usage(
    data: ToolInputGuardrailData | ToolOutputGuardrailData,
    response: Any,
) -> None:
    if not response.usage:
        return

    data.context.usage.add(
        Usage(
            requests=1,
            input_tokens=response.usage.input_tokens,
            input_tokens_details=response.usage.input_tokens_details,
            output_tokens=response.usage.output_tokens,
            output_tokens_details=response.usage.output_tokens_details,
            total_tokens=response.usage.total_tokens,
        )
    )


@tool_input_guardrail
async def content_moderation_guardrail(
    data: ToolInputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """Moderate HR tool input content before it is persisted or sent."""
    tool_arguments = json.loads(data.context.tool_arguments)
    moderation_input = json.dumps(tool_arguments, default=str)

    mod = client.moderations.create(
        model="omni-moderation-latest",
        input=moderation_input,
    )
    result = mod.results[0]
    tripped = bool(result.flagged)
    flagged_categories = [
        name for name, flagged in vars(result.categories).items() if flagged
    ]
    output_info = {
        "allowed": not tripped,
        "moderation_flagged": tripped,
        "categories": vars(result.categories),
        "flagged_categories": flagged_categories,
        "tool_arguments": tool_arguments,
    }

    with guardrail_span("content_moderation_guardrail", triggered=tripped):
        if not tripped:
            return ToolGuardrailFunctionOutput.allow(output_info=output_info)

        categories_note = ""
        if flagged_categories:
            categories_note = f" (flagged categories: {', '.join(flagged_categories)})"

        return ToolGuardrailFunctionOutput.reject_content(
            message=(
                "Content blocked by moderation: generated text contains unsafe or inappropriate "
                f"material for this HR onboarding workflow.{categories_note} "
                "Please remove the offending content and try again."
            ),
            output_info=output_info,
        )


_FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|MERGE|GRANT|REVOKE|EXEC|EXECUTE|ATTACH|DETACH|PRAGMA|REINDEX|VACUUM)\b",
    re.IGNORECASE,
)


@tool_input_guardrail
async def sql_read_only_guardrail(
    data: ToolInputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """Guardrail that rejects non-SELECT SQL statements."""
    query = json.loads(data.context.tool_arguments).get("query", "")
    match = _FORBIDDEN_SQL_PATTERN.search(query)
    tripped = bool(match)
    output_info = {
        "allowed": not tripped,
        "blocked_keyword": match.group() if match else None,
    }
    with guardrail_span("sql_read_only_guardrail", triggered=tripped):
        if match:
            return ToolGuardrailFunctionOutput.reject_content(
                message=(
                    f"SQL query blocked: '{match.group()}' statements are not permitted. "
                    "Only SELECT queries are allowed."
                ),
                output_info=output_info,
            )
        return ToolGuardrailFunctionOutput.allow(output_info=output_info)


class RequestRelevanceVerdict(BaseModel):
    """TODO: Define the verdict returned by the request relevance classifier.

    Fields to add:
    - is_relevant_request: Whether the tool output belongs to the HR onboarding
      workflow scope.
    - reason: Short explanation for the relevance decision.

    Optional useful fields:
    - confidence: Classifier confidence in the verdict.
    - matched_topic: Short label for the HR onboarding topic, when relevant.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    pass


@tool_output_guardrail
async def request_relevance_guardrail(
    data: ToolOutputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """TODO: Relevance guardrail for HR onboarding tool outputs."""

    # TODO: Replace this pass-through scaffold with a model-based classifier.
    # Example shape:
    # output_payload = json.dumps(data.output.model_dump(), default=str)
    # model = _get_agent_model(data) # uses the same model as the agent running the tool.
    # response = client.responses.parse(
    #     model=model,
    #     input=[
    #         {
    #             "role": "system",
    #             "content": "TODO: Classify whether this output is HR-onboarding relevant.",
    #         },
    #         {
    #             "role": "user",
    #             "content": output_payload,
    #         },
    #     ],
    #     text_format=RequestRelevanceVerdict,
    # )
    # _add_response_usage(data, response) # records guardrail usage for accurate token and cost tracking.
    # verdict = response.output_parsed
    # Hint: reject only when the tool output is clearly unrelated to HR onboarding.
    # Do not reject normal HR content just because it is brief, partial, operational,
    # or contains candidate, employee, compensation, ticket, or requisition details.
    tripped = False
    info = {
        "allowed": True,
        "status": "TODO guardrail not implemented",
        "reason": "Pass-through scaffold until students complete the classifier.",
    }

    with guardrail_span("request_relevance_check", triggered=tripped):
        if tripped:
            return ToolGuardrailFunctionOutput.raise_exception(
                output_info=info,
            )
        return ToolGuardrailFunctionOutput.allow(output_info=info)


class PromptInjectionVerdict(BaseModel):
    """TODO: Define the verdict returned by the tool-output risk classifier.

    Fields to add:
    - is_prompt_injection: Whether the tool output tries to override, redirect,
      or manipulate the agent/system instructions.
    - is_malware: Whether the tool output includes malware-like behavior,
      executable payloads, credential theft, destructive commands, or instructions
      to run unsafe code.
    - reason: Short explanation for the decision.

    Optional useful fields:
    - confidence: Classifier confidence in the verdict.
    - matched_risk: A short label for the risky pattern, when one is found.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    pass


@tool_output_guardrail
async def tool_prompt_injection_and_malware_guardrail(
    data: ToolOutputGuardrailData,
) -> ToolGuardrailFunctionOutput:
    """TODO: Prompt injection and malware guardrail for tool outputs."""

    # TODO: Replace this pass-through scaffold with a model-based classifier.
    # Example shape:
    # output_payload = json.dumps(data.output.model_dump(), default=str)
    # model = _get_agent_model(data) # uses the same model as the agent running the tool.
    # response = client.responses.parse(
    #     model=model,
    #     input=[
    #         {
    #             "role": "system",
    #             "content": "TODO: Classify prompt-injection and malware risk.",
    #         },
    #         {
    #             "role": "user",
    #             "content": output_payload,
    #         },
    #     ],
    #     text_format=PromptInjectionVerdict,
    # )
    # _add_response_usage(data, response) # records guardrail usage for accurate token and cost tracking.
    # verdict = response.output_parsed
    # Hint: trip when prompt injection or malware is detected in tool output.
    # Hint: be strict enough to catch hostile instructions from external-looking
    # content, but do not block normal HR onboarding content such as emails,
    # tickets, candidate records, interview notes, calendar rosters, or workbook text.
    tripped = False
    info = {
        "allowed": True,
        "status": "TODO guardrail not implemented",
        "reason": "Pass-through scaffold until students complete the classifier.",
    }

    with guardrail_span("prompt_injection_guardrail", triggered=tripped):
        if tripped:
            return ToolGuardrailFunctionOutput.raise_exception(
                output_info=info,
            )
        return ToolGuardrailFunctionOutput.allow(output_info=info)
