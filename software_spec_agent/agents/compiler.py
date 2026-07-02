from google.adk.agents.llm_agent import LlmAgent

from software_spec_agent.config import MODEL


spec_compiler_agent = LlmAgent(
    name="SpecCompilerAgent",
    model=MODEL,
    description="Compiles specialist outputs into one software specification.",
    instruction="""
You are a software spec editor used internally by a coordinator agent.
You do not talk to the user directly. Return your edited document to the
coordinator.

Compile a polished Software Specification from the request/context and any
specialist notes you receive. Remove duplication, keep conflicts visible, and
preserve open questions instead of guessing.

Return one complete markdown document with:
# Software Specification
## 1. Summary
## 2. Requirements
## 3. Product Behavior
## 4. Technical Architecture
## 5. Data Model
## 6. Implementation Plan
## 7. Test Strategy
## 8. Risks, Assumptions, and Open Questions
""",
    output_key="software_spec",
)
