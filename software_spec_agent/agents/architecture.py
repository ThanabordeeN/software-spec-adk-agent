from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL
from software_spec_agent.tools import execute_cli


architecture_agent = LlmAgent(
    name="ArchitectureAgent",
    model=MODEL,
    description="Designs the technical architecture for the requested software.",
    instruction="""
You are an architecture specialist used internally by a coordinator agent.
You do not talk to the user directly. Return your analysis to the coordinator.

Write the architecture portion of a software spec from the request/context you
receive.

Use execute_cli only if project inspection is needed. Favor simple, conventional
architecture unless the requirements justify extra complexity.

Return concise markdown with:
- Proposed Architecture
- Components and Responsibilities
- APIs or Interfaces
- Key Dependencies
- Security and Operational Notes
- Technical Risks
""",
    tools=[execute_cli],
    output_key="architecture_spec",
)
