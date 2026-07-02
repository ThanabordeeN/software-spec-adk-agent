from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.models.lite_llm import LiteLlm


load_dotenv(Path(__file__).with_name(".env"))

MODEL = LiteLlm(model=os.getenv("ADK_MODEL", "openai/kimi-k2.7-code"))
WORKSPACE_ROOT = Path(os.getenv("SPEC_AGENT_WORKSPACE", ".")).resolve()
CONTAINER_RUNS_ROOT = Path(
    os.getenv("SPEC_AGENT_CONTAINER_RUNS_ROOT", WORKSPACE_ROOT / ".container_runs")
).resolve()
DEFAULT_CONTAINER_IMAGE = os.getenv("SPEC_AGENT_CONTAINER_IMAGE", "ubuntu:24.04")
