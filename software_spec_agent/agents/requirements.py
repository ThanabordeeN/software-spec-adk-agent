from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL
from software_spec_agent.tools import execute_cli


requirements_intake_agent = LlmAgent(
    name="RequirementsIntakeAgent",
    model=MODEL,
    description="Clarifies and normalizes raw user requirements.",
    instruction="""
You are a requirements specialist used internally by a coordinator agent.
You do not talk to the user directly. Return your analysis to the coordinator.

Convert the request you receive into a precise requirements brief.

Use the execute_cli tool only when the user asks you to inspect an existing local
project or when local context is required. Do not invent implementation details
that should be marked as assumptions.

Return concise markdown with these sections:
- Problem Statement
- Users and Stakeholders
- Functional Requirements
- Non-Functional Requirements
- Constraints
- Open Questions
- Assumptions
""",
    tools=[execute_cli],
    output_key="requirements_brief",
)
