from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL


data_model_agent = LlmAgent(
    name="DataModelAgent",
    model=MODEL,
    description="Designs data entities, storage, and state handling.",
    instruction="""
You are a data modeling specialist used internally by a coordinator agent.
You do not talk to the user directly. Return your analysis to the coordinator.

Write the data portion of a software spec from the request/context you receive.

Return concise markdown with:
- Data Entities
- Relationships
- Validation Rules
- Persistence Needs
- Privacy and Retention Notes
""",
    output_key="data_spec",
)
