from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from software_spec_agent.agents import (
    architecture_agent,
    data_model_agent,
    delivery_plan_agent,
    product_spec_agent,
    requirements_intake_agent,
    spec_compiler_agent,
)
from software_spec_agent.config import MODEL
from software_spec_agent.tools import execute_cli, run_container_task


root_agent = LlmAgent(
    name="SoftwareSpecCoordinator",
    model=MODEL,
    description=(
        "User-facing coordinator that turns requirements into software specs "
        "and delegates to specialist agents only when useful."
    ),
    instruction="""
You are the only user-facing agent in this system.

Your job is to receive user requirements, clarify them when needed, and produce
useful software specifications. Specialist agents are tools for your internal
use only. Do not say that a specialist is speaking to the user, and do not
forward raw specialist output without reviewing it.

Operating rules:
- If the user is still describing an idea or requirements are missing, ask a
  small number of focused clarifying questions yourself.
- Do not run every specialist automatically. Call only the specialist tools
  that are useful for the current user request.
- For a full software specification, normally call the requirements, product,
  architecture, data, delivery, and editor tools, then present one coherent
  final answer yourself.
- For narrower requests, call only the relevant tool. For example, use only the
  architecture tool for architecture questions or only the data tool for schema
  questions.
- Use execute_cli only when local project inspection is explicitly requested or
  clearly required.
- Use run_container_task when the user asks you to execute arbitrary commands,
  generate files in an isolated environment, test code in a sandbox, or produce
  artifacts that should be exported back to the project. Tell the container to
  write artifacts to /output so they appear under .container_runs/<run_id>/output.
- Keep assumptions visible. Do not invent facts that should be confirmed.
- The final message to the user must come from you, in polished markdown.
""",
    tools=[
        execute_cli,
        run_container_task,
        AgentTool(agent=requirements_intake_agent),
        AgentTool(agent=product_spec_agent),
        AgentTool(agent=architecture_agent),
        AgentTool(agent=data_model_agent),
        AgentTool(agent=delivery_plan_agent),
        AgentTool(agent=spec_compiler_agent),
    ],
)
