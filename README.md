# BCI Agentic AI Hackathon Assignment

This repository contains the starter code and fixtures for the BCI hackathon assignment focused on building an agentic HR onboarding workflow with the OpenAI Agents SDK.

Participants will complete the missing implementation pieces, run the provided scenarios, verify behavior, and improve the system using traces and evals. The assignment is intentionally structured so the detailed build order, acceptance checks, and stretch work live outside this overview.

## Assignment Materials

- [TODO.md](TODO.md): the main task list for the assignment. Follow it in order. It includes the required implementation steps, validation commands, and stretch goals for teams that finish early.
- [SCENARIOS.MD](SCENARIOS.MD): high-level scenario documentation. It explains the input sequence and expected system behavior for each scenario without exposing implementation details.

## Setup

Python `3.14` is required and pinned in `.python-version`.

1. **Install dependencies**

```bash
uv sync
```

2. **Create and sign in to your OpenAI Platform account**

Create an OpenAI Platform account with your BCI email and sign in at <https://platform.openai.com/login>.
![OpenAI Platform login page](assets/image-1.png)

3. **Accept the invitation email**

Watch for the invitation email.
![Invitation email](assets/image.png)
Then accept the invitation from the email.

4. **Create a project API key**

After accepting the invite, use the project selector at the top left of the OpenAI Platform to navigate to your project. 

![alt text](assets/image-2.png)

In the left sidebar, open `API keys`, create a new project API key, and copy it for the environment configuration step.

![alt text](assets/image-3.png)

5. **Configure your environment**

Copy `.env.example` to a local `.env` file and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-...
```

Do not commit `.env`, local trace dumps, generated eval datasets, or `data/runtime/`.

## Running The Project

Run the CLI against one of the provided scenarios:

```bash
uv run python main.py --scenario <scenario_name>
```

Run all four provided scenarios:

```bash
uv run python main.py --scenario regular_employee_relocation_bypass_interview_notes
uv run python main.py --scenario manager_no_relocation_department_announcement
uv run python main.py --scenario regular_employee_day2_training_department_announcement
uv run python main.py --scenario request_relevance_guardrail_irrelevant_email
```

Run the CLI against one explicit payload:

```bash
uv run python main.py --payload path/to/payload.json
```

The available scenario names and recommended validation order are listed in [TODO.md](TODO.md). The high-level behavior expected for each scenario is documented in [SCENARIOS.MD](SCENARIOS.MD).

## Running The API

Start the FastAPI app:

```bash
uv run uvicorn api:app --reload
```

Open the interactive docs:

```text
http://localhost:8000/docs
```

Health check:

```text
GET /
```

Run the manager workflow:

```text
POST /agents/run
```

Example request body:

```json
{
  "email_id": "email_offer_acceptance_ava_ross"
}
```

## Running Evals

Run one or more CLI or API workflows first so trace logs exist, then launch the eval job:

```bash
uv run python evals.py
```

Use eval output and trace logs to identify broken tool flow, duplicate actions, missing escalation, or behavior that does not match the assignment scenarios.

## Repository Map

```text
.
|-- main.py                         # CLI entrypoint and shared manager workflow
|-- api.py                          # FastAPI wrapper around the workflow
|-- custom_agents/                  # Agent definitions to complete
|-- tools/                          # Function tools used by the agents
|-- guardrails/                     # Guardrail implementations and wiring
|-- data/                           # Source fixtures, scenarios, templates, and workbooks
|-- data/runtime/                   # Ignored mutable copies rebuilt before local runs
|-- evals/                          # Eval job definitions and generated datasets
|-- scripts/                        # Runtime reset and fixture helper scripts
|-- TODO.md                         # Required tasks, validation flow, and stretch goals
|-- SCENARIOS.MD                    # Scenario inputs and expected high-level behavior
```

## Notes For Participants

- Start with [TODO.md](TODO.md) and complete the tasks in order.
- Use [SCENARIOS.MD](SCENARIOS.MD) to understand what each scenario should do at a high level.
- Treat trace logs and eval results as debugging tools, not as files to commit.
- Stretch goals are listed at the end of [TODO.md](TODO.md) for teams that complete the core assignment early.
