# FORGE

### Multi-Agent Hackathon Idea Engineering

FORGE turns a raw hackathon idea into a technically credible, battle-tested,
and pitch-ready project proposal through a real Backboard-powered multi-agent
workflow.

## Demo

<video src="https://github.com/user-attachments/assets/2989b8a7-e02e-4cfb-8ffa-7a602897131f" controls width="100%"></video>

> A complete FORGE run: Architect → Engineer → Adversary → Engineer Revision → Pitcher.

## Why FORGE?

Most AI hackathon tools give you one giant response.

FORGE doesn't.

It assembles a team of specialized AI agents, each with a distinct job.
Their outputs are explicitly passed between agents, allowing later agents to
build on, critique, and improve the work of earlier agents.

The result is a proposal that has been **architected, engineered,
adversarially reviewed, revised, and packaged for presentation**.

## How It Works

```text
                         ┌─────────────────┐
                         │    RAW IDEA     │
                         └────────┬────────┘
                                  │
                                  ▼
                    ┌─────────────────────────┐
                    │       ARCHITECT         │
                    │ Technical architecture  │
                    │ Scope • Stack • Design  │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │        ENGINEER         │
                    │ APIs • Data • Repo      │
                    │ Implementation • MVP    │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │       ADVERSARY         │
                    │ Risks • Security • UX   │
                    │ Scope • Demo weaknesses │
                    └────────────┬────────────┘
                                 │
                              critique
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │   ENGINEER REVISION     │
                    │ Same Engineer thread    │
                    │ Improved implementation │
                    └────────────┬────────────┘
                                 │
                                 ▼
                    ┌─────────────────────────┐
                    │        PITCHER          │
                    │ Demo • Pitch • Proposal  │
                    └────────────┬────────────┘
                                 │
                                 ▼
                         ┌───────────────┐
                         │ FINAL PROJECT │
                         └───────────────┘
```

## What It Does

A user enters a hackathon idea. FORGE coordinates four specialist Backboard
assistants that collaborate in sequence:

**RAW IDEA → ARCHITECTURE → ENGINEERING PLAN → ADVERSARIAL REVIEW → REVISION → FINAL PITCH**

Every intermediate output is visible in the web interface, making the agent
collaboration explicit rather than hiding everything behind a single AI
response.

## Agents

### Forge Architect

Transforms the raw idea into a coherent technical architecture.

Produces:

* System architecture
* Components
* Data flow
* AI architecture
* Technology stack
* MVP scope
* Stretch goals
* Key assumptions

### Forge Engineer

Turns the architecture into a practical implementation plan.

Produces:

* Repository structure
* APIs
* Data models
* Backend/frontend architecture
* AI integration details
* Implementation sequence
* Technical risks
* Realistic MVP plan

### Forge Adversary

Ruthlessly attacks the engineering plan before the project is built.

Reviews:

* Technical feasibility
* Hidden assumptions
* Security and privacy
* Scalability
* Dependency risks
* Excessive scope
* Weak differentiation
* UX problems
* Fake or unnecessary AI usage
* Hackathon demo failure modes
* Judging weaknesses

### Forge Pitcher

Takes the validated project plan and turns it into a polished hackathon
proposal.

Produces:

* Final project specification
* Demo flow
* 60-second pitch
* Hackathon submission description
* Key differentiators
* Risks and mitigations

The Pitcher is explicitly instructed not to invent capabilities that were not
supported by the preceding agents.

## Architecture

FORGE uses a Flask backend with a single-page HTML/CSS/JavaScript frontend.

The backend creates or reuses four persisted Backboard assistants and
coordinates the workflow between them.

### Agent Workflow

1. **Architect** receives the raw idea and creates the technical architecture.
2. **Engineer** receives the Architect's output and creates the implementation
   plan.
3. **Adversary** receives the Engineer's output and performs an adversarial
   review.
4. **Engineer Revision** sends the Adversary's review back to the **same
   Engineer thread**, allowing the Engineer to revise its original plan.
5. **Pitcher** receives the complete validated context and produces the final
   proposal.

This creates a genuine multi-agent workflow rather than four independent
chatbots.

## Tech Stack

* Python 3
* Flask
* HTML
* CSS
* JavaScript
* `backboard-sdk`
* Backboard API
* JSON persistence for assistant IDs

## Project Structure

```text
forge/
├── app.py                 # Flask application and API routes
├── agents.py              # Backboard assistant management
├── workflow.py            # Multi-agent orchestration
├── templates/
│   └── index.html         # Web interface
├── static/
│   ├── app.js             # Frontend logic
│   └── style.css          # UI styling
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

## Setup

Clone the repository and install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set your Backboard API key:

```bash
export BACKBOARD_API_KEY="your-key"
```

The key is never stored in the repository.

## Run

```bash
python3 app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Example

Try:

```text
Build an AI system that helps small satellite operators avoid orbital collisions.
```

FORGE will take the idea through the complete pipeline and expose each
agent's contribution in the interface.

## Multi-Agent Collaboration

The coordinator explicitly passes outputs between specialists:

```text
Raw Idea
   │
   ▼
Architect
   │
   │ architecture
   ▼
Engineer
   │
   │ implementation plan
   ▼
Adversary
   │
   │ critique
   ▼
Engineer
   │
   │ revised plan
   ▼
Pitcher
   │
   ▼
Final Proposal
```

The critical part of the workflow is the **Adversary → Engineer revision
loop**. The adversary is not simply producing another opinion; its output is
fed back into the Engineer's existing thread to force an improved plan.

## Security

FORGE reads the Backboard API key exclusively from the
`BACKBOARD_API_KEY` environment variable.

Never:

* Hardcode API keys
* Print API keys
* Commit API keys
* Add `.env` files to source control

The repository ignores:

* `.env`
* `.venv`
* `__pycache__`
* `agents.json`
* Python bytecode

`agents.json` is generated locally and stores the persisted Backboard
assistant IDs.

## Global Hack Week — Challenge 6

FORGE was built as a **one-shot multi-agent web application** for Major League
Hacking's Global Hack Week: Agents Challenge 6.

The project satisfies the challenge's core requirements:

* **4 specialized Backboard assistants**
* **Distinct system prompts and responsibilities**
* **Real agent-to-agent data flow**
* **Adversarial review and revision loop**
* **Flask web interface**
* **Visible intermediate agent contributions**
* **Final synthesized output**
* **API key stored outside source control**

The application is designed as a local hackathon demonstration and does not
claim hosted production deployment.

## License

This project is built for educational and hackathon purposes.
