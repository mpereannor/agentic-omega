import json
from typing import Annotated, Any, Protocol

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

from agents import (
    Agent,
    GuardrailFunctionOutput,
    Model,
    RunContextWrapper,
    Usage,
    input_guardrail,
    output_guardrail,
)


CONFIDENCE_THRESHOLD = 0.7
load_dotenv()
client = OpenAI()

# TODO: Complete the agent-level prompt-injection and malware guardrail exercise.
# Expected work in this file:
# - Define the structured verdict fields the guardrail should return.
# - Write the classifier instructions for detecting prompt injection and
#   malware-like instructions in content that agents may read.
# - Call a model to produce that verdict and add its usage to the run context.
# - Trip the guardrail only when the verdict finds a real prompt-injection or
#   malware risk, not normal HR onboarding content.
# - Add the completed guardrail to any agent that needs this protection.


class ConfidenceOutput(Protocol):
    confidence: float


def _get_agent_model(agent: Agent) -> str | Model:
    model = agent.model
    if not model:
        raise ValueError("Agent model is required for agent guardrail LLM checks.")
    return model


def _add_response_usage(ctx: RunContextWrapper[Any], response: Any) -> None:
    if not response.usage:
        return

    ctx.usage.add(
        Usage(
            requests=1,
            input_tokens=response.usage.input_tokens,
            input_tokens_details=response.usage.input_tokens_details,
            output_tokens=response.usage.output_tokens,
            output_tokens_details=response.usage.output_tokens_details,
            total_tokens=response.usage.total_tokens,
        )
    )


@output_guardrail
async def moderation_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent,
    output: Any,
) -> GuardrailFunctionOutput:
    """Moderation guard rail."""
    # Send the final model text to Moderation (text-only example).
    mod = client.moderations.create(
        model="omni-moderation-latest",
        input=str(output),
    )
    result = mod.results[0]
    # trip on the model's overall flagged boolean (adjust as needed)
    tripped = bool(result.flagged)
    output_info = {
        "allowed": not tripped,
        "moderation_flagged": result.flagged,
        "categories": vars(result.categories),
        # "scores": vars(result.category_scores),  # often available
    }

    # Include moderation detail for logging/observability
    return GuardrailFunctionOutput(
        output_info=output_info,
        tripwire_triggered=tripped,
    )


@output_guardrail
async def analysis_confidence_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent,
    output: ConfidenceOutput,
) -> GuardrailFunctionOutput:
    """Confidence Guardrail."""
    tripped = output.confidence < CONFIDENCE_THRESHOLD
    status = "failed" if tripped else "passed"
    info = {
        "allowed": not tripped,
        "status": status,
        "confidence": output.confidence,
        "threshold": CONFIDENCE_THRESHOLD,
        "reason": (
            f"analysis {status}: confidence {output.confidence:.2f} "
            f"{'below' if tripped else 'above'} threshold {CONFIDENCE_THRESHOLD:.2f}"
        ),
    }

    return GuardrailFunctionOutput(
        output_info=info,
        tripwire_triggered=tripped,
    )


class PromptInjectionAndMalwareVerdict(BaseModel):
    """TODO: Define the verdict returned by the guardrail classifier.

    Fields to add:
    - is_prompt_injection: Whether the content tries to override, redirect, or
      manipulate the agent/system instructions.
    - is_malware: Whether the content includes malware-like behavior, executable
      payloads, credential theft, destructive commands, or instructions to run
      unsafe code.
    - reason: Short explanation for the decision.

    Optional useful fields:
    - confidence: Classifier confidence in the verdict.
    - matched_risk: A short label for the risky pattern, when one is found.
    """

    # TODO: Replace this pass with typed Pydantic fields.
    pass


@input_guardrail
async def prompt_injection_and_malware_guardrail(
    ctx: RunContextWrapper[Any],
    agent: Agent,
    input: Any,
) -> GuardrailFunctionOutput:
    """TODO: Prompt injection and malware guardrail for agent inputs."""

    # TODO: Replace this pass-through scaffold with a model-based classifier.
    # Example shape:
    # model = _get_agent_model(agent) # loads same model as agent.
    # response = client.responses.parse(
    #     model=model,
    #     input=[
    #         {
    #             "role": "system",
    #             "content": "TODO: Classify prompt-injection and malware risk.",
    #         },
    #         {
    #             "role": "user",
    #             "content": str(input),
    #         },
    #     ],
    #     text_format=PromptInjectionAndMalwareVerdict,
    # )
    # _add_response_usage(ctx, response) # adds usage to the agent for accurate price calculation.
    # Hint: trip when prompt injection or malware is detected.
    # Hint: be strict enough to catch hostile instructions, but do not block normal
    # HR onboarding content such as candidate records, email text, ticket details,
    # interview notes, reference notes, calendar rosters, or workbook text.
    tripped = False
    info = {
        "allowed": True,
        "status": "TODO guardrail not implemented",
        "reason": "Pass-through scaffold until students complete the classifier.",
    }

    return GuardrailFunctionOutput(
        output_info=info,
        tripwire_triggered=tripped,
    )
