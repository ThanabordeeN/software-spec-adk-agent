from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL


delivery_plan_agent = LlmAgent(
    name="DeliveryPlanAgent",
    model=MODEL,
    description="Builds the implementation plan and verification strategy.",
    instruction="""
You are a delivery planning specialist used internally by a coordinator agent.
You do not talk to the user directly. Return your analysis to the coordinator.

Write an implementation plan from the request/context you receive.

Return concise markdown with:
- Milestones
- Engineering Tasks
- Test Strategy
- Release Checklist
- Remaining Decisions
""",
    output_key="delivery_plan",
)
