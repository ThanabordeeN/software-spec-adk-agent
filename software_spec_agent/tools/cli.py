from __future__ import annotations

import shlex
import subprocess
from pathlib import Path

from software_spec_agent.config import WORKSPACE_ROOT


MAX_OUTPUT_CHARS = 6000
ALLOWED_COMMANDS = {
    "pwd",
    "ls",
    "find",
    "rg",
    "cat",
    "sed",
    "head",
    "tail",
    "wc",
    "git",
}
ALLOWED_GIT_SUBCOMMANDS = {"status", "diff", "log", "show", "branch"}
DENIED_ARGS_BY_COMMAND = {
    "find": {"-delete", "-exec", "-execdir", "-ok", "-okdir"},
    "sed": {"-i", "--in-place"},
    "git": {"-C", "--git-dir", "--work-tree", "--output"},
}


def _looks_like_external_path(value: str) -> bool:
    if value.startswith("-"):
        return False
    path = Path(value)
    return path.is_absolute() or ".." in path.parts


def execute_cli(command: str, relative_cwd: str = ".") -> dict:
    """Run a constrained CLI command for workspace inspection.

    Args:
        command: Command to run. Shell operators are not supported.
        relative_cwd: Workspace-relative directory where the command should run.

    Returns:
        A dictionary with status, command, cwd, exit_code, stdout, and stderr.
    """
    try:
        args = shlex.split(command)
    except ValueError as exc:
        return {"status": "error", "error": f"Could not parse command: {exc}"}

    if not args:
        return {"status": "error", "error": "Command is empty."}

    executable = args[0]
    if executable not in ALLOWED_COMMANDS:
        return {
            "status": "error",
            "error": (
                f"Command '{executable}' is not allowed. "
                f"Allowed commands: {', '.join(sorted(ALLOWED_COMMANDS))}."
            ),
        }

    denied_args = DENIED_ARGS_BY_COMMAND.get(executable, set())
    if any(arg in denied_args for arg in args[1:]):
        return {
            "status": "error",
            "error": f"Command '{executable}' contains a denied argument.",
        }

    external_paths = [arg for arg in args[1:] if _looks_like_external_path(arg)]
    if external_paths:
        return {
            "status": "error",
            "error": (
                "Command arguments must use paths inside the configured "
                f"workspace. Rejected: {', '.join(external_paths)}."
            ),
        }

    if executable == "git" and len(args) > 1 and args[1] not in ALLOWED_GIT_SUBCOMMANDS:
        return {
            "status": "error",
            "error": (
                f"git subcommand '{args[1]}' is not allowed. "
                f"Allowed git subcommands: {', '.join(sorted(ALLOWED_GIT_SUBCOMMANDS))}."
            ),
        }

    cwd = (WORKSPACE_ROOT / relative_cwd).resolve()
    if WORKSPACE_ROOT != cwd and WORKSPACE_ROOT not in cwd.parents:
        return {
            "status": "error",
            "error": f"relative_cwd must stay inside {WORKSPACE_ROOT}.",
        }

    if not cwd.exists() or not cwd.is_dir():
        return {"status": "error", "error": f"Directory does not exist: {cwd}"}

    try:
        completed = subprocess.run(
            args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "error", "error": "Command timed out after 15 seconds."}
    except OSError as exc:
        return {"status": "error", "error": str(exc)}

    stdout = completed.stdout[-MAX_OUTPUT_CHARS:]
    stderr = completed.stderr[-MAX_OUTPUT_CHARS:]
    return {
        "status": "success" if completed.returncode == 0 else "error",
        "command": command,
        "cwd": str(cwd),
        "exit_code": completed.returncode,
        "stdout": stdout,
        "stderr": stderr,
    }
