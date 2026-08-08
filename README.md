# FORGE

FORGE is an AI-powered hackathon idea engineering platform. It turns a raw project idea into a technically credible,
battle-tested hackathon proposal through a real Backboard-powered multi-agent workflow.

## What It Does

A user enters a hackathon idea. FORGE coordinates four specialist Backboard assistants that collaborate in sequence:

**RAW IDEA → ARCHITECTURE → ENGINEERING PLAN → ADVERSARIAL REVIEW → REVISION → FINAL PITCH**

The intermediate outputs are visible in the web interface so the teamwork is explicit rather than hidden behind one
generic AI response.

## Architecture

FORGE uses a Flask backend and a single-page HTML/CSS/JavaScript frontend. The backend creates or reuses four persisted
Backboard assistants, stores their IDs in `agents.json`, and coordinates separate assistant threads where appropriate.

Workflow:

1. **Architect** receives the raw idea and creates a technical architecture.
2. **Engineer** receives the Architect output and creates a practical implementation plan.
3. **Adversary** receives the Engineer output and critiques technical risks, scope, security, UX, and demo failure modes.
4. **Engineer Revision** sends the Adversary review back to the same Engineer thread so the Engineer revises its plan under
   critique.
5. **Pitcher** receives the Architect output, original Engineer plan, Adversary review, and revised Engineer plan to produce
   the final polished proposal.

## Agents

- **Forge Architect**: Converts raw ideas into coherent technical architecture, components, data flow, AI architecture,
  technology stack, MVP scope, stretch goals, and assumptions.
- **Forge Engineer**: Turns the Architect's proposal into a repository structure, APIs, data models, backend/frontend plan,
  AI integration details, implementation sequence, risks, and realistic MVP plan.
- **Forge Adversary**: Ruthlessly reviews the Engineer's plan for impossibilities, hidden assumptions, security/privacy
  issues, scalability risks, dependency risks, excessive scope, weak differentiation, UX problems, fake AI usage, demo risks,
  and judging weaknesses.
- **Forge Pitcher**: Uses the validated plan to produce a polished hackathon proposal, demo flow, 60-second pitch, and
  submission description without inventing unsupported capabilities.

## Tech Stack

- Python 3
- Flask
- HTML, CSS, and JavaScript
- Official `backboard-sdk` Python package
- Backboard API
- Local JSON persistence for assistant IDs (`agents.json`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then set your Backboard API key as an environment variable:

```bash
export BACKBOARD_API_KEY="your-key"
```

## Run

```bash
python3 app.py
```

Expected local URL:

```text
http://127.0.0.1:5000
```

## Example

Try this idea:

```text
Build an AI system that helps small satellite operators avoid orbital collisions.
```

## Multi-Agent Workflow

The coordinator explicitly passes outputs between agents:

- Raw idea is sent to the Architect.
- Architect output is sent to the Engineer.
- Engineer output is sent to the Adversary.
- Adversary output is sent back to the same Engineer thread for revision.
- Architect output, original Engineer output, Adversary review, and revised Engineer output are sent to the Pitcher.

This demonstrates actual agent collaboration and keeps every specialist contribution visible in the UI.

## Security

FORGE reads the Backboard API key exclusively from the `BACKBOARD_API_KEY` environment variable. Do not hardcode API keys,
print them, commit them, or put them in source control. `.env`, virtual environments, Python bytecode, and `agents.json` are
ignored by `.gitignore`.

## Challenge 6

This project was built as a one-shot multi-agent workflow using Backboard. It is intended as a local hackathon demonstration
application and does not claim hosted production deployment.
