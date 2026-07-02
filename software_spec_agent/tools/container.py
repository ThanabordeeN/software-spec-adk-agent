from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from software_spec_agent.config import (
    CONTAINER_RUNS_ROOT,
    DEFAULT_CONTAINER_IMAGE,
    WORKSPACE_ROOT,
)


MAX_OUTPUT_CHARS = 12000
MAX_TIMEOUT_SECONDS = 600
ALLOWED_NETWORK_MODES = {"none", "bridge"}
ALLOWED_SHELLS = {"sh", "bash"}


def _safe_run_id(run_id: str | None) -> str:
    if not run_id:
        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"run_{stamp}_{uuid4().hex[:8]}"

    cleaned = re.sub(r"[^a-zA-Z0-9_.-]", "_", run_id).strip("._-")
    return cleaned[:80] or f"run_{uuid4().hex[:8]}"


def _ensure_inside_workspace(path: Path) -> None:
    if WORKSPACE_ROOT != path and WORKSPACE_ROOT not in path.parents:
        raise ValueError(f"Path must stay inside workspace root: {WORKSPACE_ROOT}")


def _list_output_files(output_dir: Path) -> list[dict]:
    files = []
    for path in sorted(output_dir.rglob("*")):
        if path.is_symlink():
            files.append(
                {
                    "path": str(path.relative_to(WORKSPACE_ROOT)),
                    "type": "symlink",
                    "target": path.readlink().as_posix(),
                }
            )
            continue

        if path.is_file():
            files.append(
                {
                    "path": str(path.relative_to(WORKSPACE_ROOT)),
                    "type": "file",
                    "size_bytes": path.stat().st_size,
                }
            )
    return files


def run_container_task(
    command: str,
    image: str = DEFAULT_CONTAINER_IMAGE,
    run_id: str | None = None,
    network: str = "none",
    timeout_seconds: int = 120,
    shell: str = "sh",
) -> dict:
    """Run an arbitrary command inside an isolated Docker container.

    The container receives two bind mounts:
    - /workspace: a run-specific scratch workspace on the host.
    - /output: a run-specific output directory on the host.

    Anything written to /output is available under .container_runs/<run_id>/output
    in the project root after the container exits.

    Args:
        command: Command string executed inside the container.
        image: Docker image to run. Defaults to SPEC_AGENT_CONTAINER_IMAGE.
        run_id: Optional stable run id. Unsafe characters are normalized.
        network: Docker network mode. Use "none" or "bridge".
        timeout_seconds: Max runtime in seconds, capped at 600.
        shell: Shell used inside the container, either "sh" or "bash".

    Returns:
        A dictionary with status, run paths, exit code, stdout, stderr, and
        output file metadata.
    """
    if not command.strip():
        return {"status": "error", "error": "Command is empty."}

    if network not in ALLOWED_NETWORK_MODES:
        return {
            "status": "error",
            "error": f"network must be one of: {', '.join(sorted(ALLOWED_NETWORK_MODES))}.",
        }

    if shell not in ALLOWED_SHELLS:
        return {
            "status": "error",
            "error": f"shell must be one of: {', '.join(sorted(ALLOWED_SHELLS))}.",
        }

    safe_timeout = max(1, min(int(timeout_seconds), MAX_TIMEOUT_SECONDS))
    safe_run_id = _safe_run_id(run_id)
    run_dir = (CONTAINER_RUNS_ROOT / safe_run_id).resolve()
    workspace_dir = run_dir / "workspace"
    output_dir = run_dir / "output"

    try:
        _ensure_inside_workspace(run_dir)
    except ValueError as exc:
        return {"status": "error", "error": str(exc)}

    workspace_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    docker_command = [
        "docker",
        "run",
        "--rm",
        "--name",
        f"spec-agent-{safe_run_id[:48]}",
        "--workdir",
        "/workspace",
        "--network",
        network,
        "--memory",
        "2g",
        "--cpus",
        "2",
        "--pids-limit",
        "256",
        "--mount",
        f"type=bind,src={workspace_dir},dst=/workspace",
        "--mount",
        f"type=bind,src={output_dir},dst=/output",
        image,
        shell,
        "-lc",
        command,
    ]

    try:
        completed = subprocess.run(
            docker_command,
            cwd=WORKSPACE_ROOT,
            capture_output=True,
            text=True,
            timeout=safe_timeout + 10,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "error": f"Container timed out after {safe_timeout} seconds.",
            "run_id": safe_run_id,
            "run_dir": str(run_dir),
            "workspace_dir": str(workspace_dir),
            "output_dir": str(output_dir),
            "output_files": _list_output_files(output_dir),
        }
    except OSError as exc:
        return {"status": "error", "error": str(exc)}

    return {
        "status": "success" if completed.returncode == 0 else "error",
        "run_id": safe_run_id,
        "image": image,
        "network": network,
        "timeout_seconds": safe_timeout,
        "run_dir": str(run_dir),
        "workspace_dir": str(workspace_dir),
        "output_dir": str(output_dir),
        "exit_code": completed.returncode,
        "stdout": completed.stdout[-MAX_OUTPUT_CHARS:],
        "stderr": completed.stderr[-MAX_OUTPUT_CHARS:],
        "output_files": _list_output_files(output_dir),
    }
