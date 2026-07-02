# Software Spec ADK Agent

This project defines a small Google ADK multi-agent workflow that turns raw user requirements into a structured software specification.

This `app/` directory is the self-contained, pushable ADK app. Run setup and
ADK commands from this directory.

The root agent is a single user-facing coordinator. It can call specialized
sub-agents as internal tools, so it does not run every specialist on every turn.

- `RequirementsIntakeAgent`: normalizes the user request into a requirements brief.
- `ProductSpecAgent`: writes product scope, workflows, and acceptance criteria.
- `ArchitectureAgent`: proposes components, interfaces, dependencies, and risks.
- `DataModelAgent`: defines entities, relationships, validation, and persistence.
- `DeliveryPlanAgent`: creates milestones, tasks, and verification strategy.
- `SpecCompilerAgent`: compiles the final `# Software Specification` document.

The coordinator is the only agent that responds to the user. Specialist agents
return internal results to the coordinator.

The coordinator plus selected specialists include an `execute_cli` function tool
for constrained workspace inspection. It allows read-oriented commands such as
`pwd`, `ls`, `find`, `rg`, `cat`, `sed`, `head`, `tail`, `wc`, and selected `git`
subcommands.

The coordinator also has `run_container_task`, which runs arbitrary commands in
an isolated Docker container. The container gets:

- `/workspace`: scratch files for that run.
- `/output`: exported files copied back to the host under `.container_runs/<run_id>/output`.

Example command inside the container:

```sh
echo "hello" > /output/result.txt
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example software_spec_agent/.env
```

Edit `software_spec_agent/.env` and set `OPENAI_API_KEY`.

The agent uses ADK's LiteLLM integration by default:

```bash
ADK_MODEL="openai/kimi-k2.7-code"
OPENAI_API_BASE="https://opencode.ai/zen/go/v1"
```

For an OpenAI-compatible provider, set `ADK_MODEL` to the LiteLLM model name and
set `OPENAI_API_BASE` if that provider requires a custom base URL.

If you see `Incorrect API key provided` from OpenAI, the request is still going
to OpenAI's endpoint. Set `OPENAI_API_BASE` in `software_spec_agent/.env` to the
base URL from your provider.

## Run

Run the agent from this directory:

```bash
adk run software_spec_agent
```

Or start the ADK web UI:

```bash
adk web . --port 8000
```

Then select `software_spec_agent` and provide a requirement, for example:

```text
Build a task management web app for a small agency. It needs projects, tasks,
assignees, deadlines, comments, file attachments, and email notifications.
```

## CLI Tool Configuration

By default, `execute_cli` runs inside the current project directory. To point it at another local project, set:

```bash
SPEC_AGENT_WORKSPACE="/path/to/project"
SPEC_AGENT_CONTAINER_RUNS_ROOT=".container_runs"
```

## Project Layout

```text
software_spec_agent/
  agent.py              # ADK entrypoint; exports root_agent
  coordinator.py        # User-facing coordinator agent
  config.py             # .env loading, model, workspace config
  agents/
    requirements.py     # Requirements specialist
    product.py          # Product behavior specialist
    architecture.py     # Technical architecture specialist
    data_model.py       # Data model specialist
    delivery.py         # Delivery and testing specialist
    compiler.py         # Final spec editor
  tools/
    cli.py              # Constrained CLI execution tool
    container.py        # Docker container execution/export tool
```
