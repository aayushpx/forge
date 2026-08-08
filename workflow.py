"""FORGE multi-agent workflow coordinator."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Any

import requests

from agents import ForgeAgentError, ensure_agents, get_client, sanitize_error


BASE_URL = "https://app.backboard.io/api"


class ForgeWorkflowError(RuntimeError):
    """Raised when a FORGE workflow stage fails."""

    def __init__(self, stage: str, message: str):
        super().__init__(message)
        self.stage = stage


@dataclass(frozen=True)
class ModelChoice:
    provider: str
    name: str
    thinking: dict[str, Any] | None = None


DEFAULT_MODEL = ModelChoice("openai", "gpt-4o")


def _field(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def discover_model_choices() -> dict[str, ModelChoice]:
    """Choose reliable Backboard models without inventing unavailable IDs.

    The app queries Backboard's model library when possible. If discovery fails, it falls back to the documented
    default openai/gpt-4o rather than guessing.
    """

    api_key = os.environ.get("BACKBOARD_API_KEY")
    if not api_key:
        return {stage: DEFAULT_MODEL for stage in ("architect", "engineer", "adversary", "pitcher")}

    try:
        response = requests.get(
            f"{BASE_URL}/models",
            headers={"X-API-Key": api_key},
            params={"model_type": "llm", "limit": 500},
            timeout=12,
        )
        response.raise_for_status()
        models = response.json().get("models", [])
    except Exception:
        return {stage: DEFAULT_MODEL for stage in ("architect", "engineer", "adversary", "pitcher")}

    by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for model in models:
        provider = model.get("provider")
        name = model.get("name")
        if provider and name:
            by_key[(provider, name)] = model

    def pick(candidates: list[tuple[str, str]], require_thinking: bool = False) -> ModelChoice:
        for provider, name in candidates:
            model = by_key.get((provider, name))
            if model and (not require_thinking or model.get("supports_thinking")):
                thinking = {"effort": "medium"} if provider in {"openai", "xai", "google"} and model.get("supports_thinking") else None
                return ModelChoice(provider, name, thinking)
        for model in models:
            if model.get("provider") == "openai" and model.get("name") == "gpt-4o":
                return DEFAULT_MODEL
        return DEFAULT_MODEL

    return {
        "architect": pick([
            ("openai", "o3"),
            ("anthropic", "claude-sonnet-4-20250514"),
            ("openai", "gpt-4o"),
        ], require_thinking=True),
        "engineer": pick([
            ("anthropic", "claude-sonnet-4-20250514"),
            ("openai", "gpt-4o"),
            ("openrouter", "moonshotai/kimi-k2.6"),
        ]),
        "adversary": pick([
            ("openai", "o3"),
            ("anthropic", "claude-sonnet-4-20250514"),
            ("openai", "gpt-4o"),
        ], require_thinking=True),
        "pitcher": pick([
            ("openai", "gpt-4o-mini"),
            ("openai", "gpt-4o"),
            ("openrouter", "moonshotai/kimi-k2.6"),
        ]),
    }


async def _send_with_retry(
    *,
    stage: str,
    content: str,
    assistant_id: str | None = None,
    thread_id: str | None = None,
    model: ModelChoice = DEFAULT_MODEL,
) -> Any:
    client = get_client()
    last_error: Exception | None = None

    for attempt in range(2):
        try:
            kwargs: dict[str, Any] = {
                "llm_provider": model.provider,
                "model_name": model.name,
                "stream": False,
                "memory": "off",
            }
            if assistant_id:
                kwargs["assistant_id"] = assistant_id
            if thread_id:
                kwargs["thread_id"] = thread_id
            if model.thinking:
                kwargs["thinking"] = model.thinking

            response = await client.send_message(content, **kwargs)
            output = _field(response, "content") or _field(response, "message")
            status = _field(response, "status")
            if status and str(status).upper() == "FAILED":
                raise ForgeWorkflowError(stage, f"Backboard reported a failed run for {stage}.")
            if not output or not str(output).strip():
                raise ForgeWorkflowError(stage, f"{stage} produced no content.")
            return response
        except Exception as exc:  # noqa: BLE001 - retry once, then sanitize for UI
            last_error = exc
            if attempt == 0:
                await asyncio.sleep(0.75)
                continue

    raise ForgeWorkflowError(stage, f"{stage} failed after retry: {sanitize_error(last_error or 'unknown error')}")


def _content(response: Any) -> str:
    return str(_field(response, "content") or _field(response, "message") or "").strip()


async def run_forge_workflow(idea: str) -> dict[str, str | bool]:
    """Run Architect → Engineer → Adversary → Engineer revision → Pitcher."""

    cleaned_idea = idea.strip()
    if not cleaned_idea:
        raise ForgeWorkflowError("input", "Project idea is required.")

    try:
        assistant_ids = await ensure_agents()
    except ForgeAgentError as exc:
        raise ForgeWorkflowError("assistant setup", sanitize_error(exc)) from exc

    models = discover_model_choices()

    architect_prompt = f"""
RAW HACKATHON IDEA:
{cleaned_idea}

Transform this raw idea into the required technical architecture. Use clear Markdown sections.
""".strip()
    architect_response = await _send_with_retry(
        stage="Architect",
        content=architect_prompt,
        assistant_id=assistant_ids["architect"],
        model=models["architect"],
    )
    architect_output = _content(architect_response)

    engineer_prompt = f"""
You are receiving the Forge Architect's complete output. Explicitly consume it and turn it into a practical implementation plan.

RAW IDEA:
{cleaned_idea}

ARCHITECT OUTPUT:
{architect_output}
""".strip()
    engineer_response = await _send_with_retry(
        stage="Engineer",
        content=engineer_prompt,
        assistant_id=assistant_ids["engineer"],
        model=models["engineer"],
    )
    engineer_output = _content(engineer_response)
    engineer_thread_id = _field(engineer_response, "thread_id")

    adversary_prompt = f"""
You are receiving the Forge Engineer's complete implementation plan. Explicitly consume it and perform a ruthless but constructive technical review.

RAW IDEA:
{cleaned_idea}

ENGINEER IMPLEMENTATION PLAN:
{engineer_output}
""".strip()
    adversary_response = await _send_with_retry(
        stage="Adversary",
        content=adversary_prompt,
        assistant_id=assistant_ids["adversary"],
        model=models["adversary"],
    )
    adversary_output = _content(adversary_response)

    revision_prompt = f"""
The Forge Adversary has reviewed your implementation plan. Revise your original plan in this SAME Engineer thread.

You must:
- Explicitly state that you consumed the Adversary review
- List the changes made
- Address valid criticisms
- Remove unrealistic scope where necessary
- Preserve useful architecture from the Architect
- Produce a final implementation plan

ARCHITECT OUTPUT FOR CONTEXT:
{architect_output}

YOUR ORIGINAL IMPLEMENTATION PLAN:
{engineer_output}

ADVERSARY REVIEW:
{adversary_output}
""".strip()
    revised_response = await _send_with_retry(
        stage="Engineer Revision",
        content=revision_prompt,
        thread_id=str(engineer_thread_id),
        model=models["engineer"],
    )
    revised_output = _content(revised_response)

    pitcher_prompt = f"""
Create the final FORGE project proposal using only the validated information below.

RAW IDEA:
{cleaned_idea}

ARCHITECT OUTPUT:
{architect_output}

ORIGINAL ENGINEER OUTPUT:
{engineer_output}

ADVERSARY REVIEW:
{adversary_output}

REVISED ENGINEER OUTPUT (USE THIS AS THE FINAL BUILD PLAN):
{revised_output}
""".strip()
    pitcher_response = await _send_with_retry(
        stage="Pitcher",
        content=pitcher_prompt,
        assistant_id=assistant_ids["pitcher"],
        model=models["pitcher"],
    )
    pitcher_output = _content(pitcher_response)

    return {
        "success": True,
        "idea": cleaned_idea,
        "architect": architect_output,
        "engineer": engineer_output,
        "adversary": adversary_output,
        "revised_engineer": revised_output,
        "pitcher": pitcher_output,
    }


def run_workflow_sync(idea: str) -> dict[str, str | bool]:
    return asyncio.run(run_forge_workflow(idea))
