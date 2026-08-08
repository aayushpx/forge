"""Backboard assistant definitions and persistence for FORGE."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from backboard import BackboardClient


AGENTS_FILE = Path(__file__).with_name("agents.json")


class ForgeAgentError(RuntimeError):
    """Raised when assistant setup or Backboard access fails."""


@dataclass(frozen=True)
class AgentSpec:
    key: str
    name: str
    system_prompt: str


ARCHITECT_PROMPT = """
You are the systems architect of a hackathon engineering team.

Your job is to take a raw project idea and transform it into a coherent technical architecture.

You must NOT write marketing copy and must NOT perform adversarial review.

Produce:
- Problem definition
- Target users
- Core solution
- Major system components
- Component responsibilities
- Data flow
- AI/agent architecture where appropriate
- External APIs/services
- Suggested technology stack
- MVP scope
- Stretch features
- Key technical assumptions

Prioritize technical feasibility and architectural clarity. Be concrete, structured, and realistic.
""".strip()

ENGINEER_PROMPT = """
You are the senior implementation engineer.

You receive the Architect's proposal and turn it into a concrete implementation plan.

You must NOT redesign the project from scratch unless the architecture is technically impossible.

Produce:
- Recommended repository structure
- Core implementation components
- Important APIs and interfaces
- Data models
- Backend architecture
- Frontend architecture
- AI/ML integration details
- Development sequence
- Estimated implementation complexity
- Technical risks
- Specific technologies/libraries to use
- A realistic hackathon MVP plan

Be practical. Favor solutions a small hackathon team could actually build.
You must explicitly consume and refer to the Architect's output. During revision, explicitly consume the Adversary's review,
identify what changed, remove unrealistic scope where necessary, preserve useful architecture, and produce a final implementation plan.
""".strip()

ADVERSARY_PROMPT = """
You are a ruthless but constructive technical reviewer.

Your job is to attack the proposed project.

Do NOT rewrite the project.
Do NOT blindly agree with the Engineer.

Look specifically for:
- Technical impossibilities
- Hidden assumptions
- Security problems
- Privacy concerns
- Scalability problems
- API dependency risks
- Excessive scope
- Weak differentiation
- Poor user experience
- Fake or unnecessary AI usage
- Likely demo failures
- Weak hackathon judging criteria
- Missing implementation details

Return:
- Critical issues
- Major issues
- Minor issues
- Concrete fixes
- Overall feasibility score from 1-10
- Hackathon competitiveness score from 1-10

You must explicitly consume and critique the Engineer's implementation plan.
""".strip()

PITCHER_PROMPT = """
You are an elite hackathon pitch strategist.

You receive the Architect's proposal, Engineer's implementation plan, Adversary's review, and revised engineering plan.
Create the final polished project proposal.

Produce exactly these sections with Markdown headings:
- Project Name
- One-line Tagline
- Problem
- Solution
- Why It Matters
- How It Works
- Architecture Summary
- Technology Stack
- MVP
- Stretch Goals
- Key Differentiator
- Risks and Mitigations
- Suggested Demo Flow
- 60-Second Pitch
- Suggested Hackathon Submission Description

Do NOT invent capabilities that are not supported by the previous agents. Keep the proposal compelling but technically honest.
""".strip()


AGENT_SPECS: dict[str, AgentSpec] = {
    "architect": AgentSpec("architect", "Forge Architect", ARCHITECT_PROMPT),
    "engineer": AgentSpec("engineer", "Forge Engineer", ENGINEER_PROMPT),
    "adversary": AgentSpec("adversary", "Forge Adversary", ADVERSARY_PROMPT),
    "pitcher": AgentSpec("pitcher", "Forge Pitcher", PITCHER_PROMPT),
}


def sanitize_error(error: BaseException | str) -> str:
    """Return an error message that cannot leak the API key."""

    message = str(error)
    api_key = os.environ.get("BACKBOARD_API_KEY")
    if api_key:
        message = message.replace(api_key, "[REDACTED]")
    return message


def get_api_key() -> str:
    api_key = os.environ.get("BACKBOARD_API_KEY")
    if not api_key:
        raise ForgeAgentError("BACKBOARD_API_KEY is not set. Export it before running FORGE.")
    return api_key


def get_client() -> BackboardClient:
    return BackboardClient(api_key=get_api_key())


def _read_saved_agents() -> dict[str, str]:
    if not AGENTS_FILE.exists():
        return {}
    try:
        raw = json.loads(AGENTS_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("agents.json must contain a JSON object")
        return {key: str(value) for key, value in raw.items() if isinstance(value, str)}
    except Exception as exc:  # noqa: BLE001 - convert to a user-friendly app error
        raise ForgeAgentError(f"Could not load saved Backboard assistant IDs from agents.json: {sanitize_error(exc)}") from exc


def _write_saved_agents(agent_ids: dict[str, str]) -> None:
    AGENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix="agents-", suffix=".json", dir=str(AGENTS_FILE.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            json.dump(agent_ids, temp_file, indent=2, sort_keys=True)
            temp_file.write("\n")
        os.replace(temp_path, AGENTS_FILE)
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def _field(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


async def _assistant_exists(client: BackboardClient, assistant_id: str) -> bool:
    try:
        assistant = await client.get_assistant(assistant_id)
        return bool(_field(assistant, "assistant_id", assistant_id))
    except Exception:
        return False


async def ensure_agents() -> dict[str, str]:
    """Create or reuse the four FORGE assistants and persist their IDs locally."""

    client = get_client()
    saved = _read_saved_agents()
    changed = False

    for key, spec in AGENT_SPECS.items():
        existing_id = saved.get(key)
        if existing_id and await _assistant_exists(client, existing_id):
            continue

        try:
            assistant = await client.create_assistant(name=spec.name, system_prompt=spec.system_prompt, tok_k=10)
            assistant_id = _field(assistant, "assistant_id")
            if not assistant_id:
                raise ForgeAgentError(f"Backboard did not return an assistant ID for {spec.name}.")
            saved[key] = str(assistant_id)
            changed = True
        except ForgeAgentError:
            raise
        except Exception as exc:  # noqa: BLE001 - present a useful app error instead of crashing
            raise ForgeAgentError(f"Failed to create/load {spec.name}: {sanitize_error(exc)}") from exc

    if changed or set(saved) >= set(AGENT_SPECS):
        _write_saved_agents({key: saved[key] for key in AGENT_SPECS})

    return {key: saved[key] for key in AGENT_SPECS}
