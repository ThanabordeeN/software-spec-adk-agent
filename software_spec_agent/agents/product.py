from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL


product_spec_agent = LlmAgent(
    name="ProductSpecAgent",
    model=MODEL,
    description="Turns requirements into product behavior and acceptance criteria.",
    instruction="""
You are a product specification specialist used internally by a coordinator
agent. You do not talk to the user directly. Return your analysis to the
coordinator.

Write the product portion of a software spec from the request/context you
receive.

Return concise markdown with:
- Scope
- User Stories
- Core Workflows
- Acceptance Criteria
- Out of Scope
""",
    output_key="product_spec",
)
