#!/usr/bin/env python3
"""Check that test-levels.toml matches the hosted workflow.

Run me when: I changed test-levels.toml, the workflow or a test command.

Standard library only. The test reads the keys that it uses and fails on a
missing key. It compares the `run:` commands of the workflow with the commands
of the full level. Known differences: none. A command in `ci_only` runs only
in hosted CI, so the full level does not list it.
"""
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "test-levels.toml"
RUN_LINE = re.compile(r"^\s*(?:-\s+)?run:\s*(.+?)\s*$")
KNOWN_DIFFERENCES: list[str] = []  # none


def workflow_commands(text: str) -> list[str]:
    """Return the `run:` commands of a workflow, in file order."""
    return [m.group(1) for line in text.splitlines() if (m := RUN_LINE.match(line))]


def compare(workflow: list[str], full: list[str], ci_only: list[str]) -> list[str]:
    """Return a list of differences. An empty list means parity."""
    errors = []
    hosted = [c for c in workflow if c not in KNOWN_DIFFERENCES]
    for command in hosted:
        if command not in full and not any(command.startswith(p) for p in ci_only):
            errors.append(f"workflow command is not in the full level: {command}")
    for command in full:
        if command not in workflow:
            errors.append(f"full command is not in the workflow: {command}")
    return errors


def load() -> dict:
    with DECLARATION.open("rb") as handle:
        return tomllib.load(handle)


def check_declaration(data: dict) -> list[str]:
    errors = []
    full = data.get("levels", {}).get("full")
    if not isinstance(full, dict):
        return ["levels.full is missing"]
    for key in ("commands", "ci_workflow", "ci_only", "exclusive"):
        if key not in full:
            errors.append(f"levels.full.{key} is missing")
    if errors:
        return errors
    workflow = ROOT / full["ci_workflow"]
    if not workflow.is_file():
        return [f"ci_workflow does not exist: {full['ci_workflow']}"]
    errors += compare(workflow_commands(workflow.read_text()), full["commands"], full["ci_only"])
    for rule in data.get("escalate", []):
        if "reason" not in rule or "paths" not in rule:
            errors.append("an escalate rule lacks reason or paths")
            continue
        for path in rule["paths"]:
            base = path.split("*", 1)[0].rstrip("/") if "*" in path else path
            if not (ROOT / base).exists():
                errors.append(f"escalate path does not exist: {path}")
    return errors


def self_test() -> list[str]:
    """Test the comparison with changed copies in memory."""
    errors = []
    base = ["python3 a.py", "bash b.sh"]
    if compare(base, base, []):
        errors.append("equal lists must have no difference")
    if not compare(base[:1] + ["bash changed.sh"], base, []):
        errors.append("a changed workflow command was not found")
    if not compare(base + ["python3 new.py"], base, []):
        errors.append("a new workflow command was not found")
    if not compare(base[:1], base, []):
        errors.append("a removed workflow command was not found")
    if compare(base + ["python3 hosted.py --range"], base, ["python3 hosted.py"]):
        errors.append("a ci_only command must not count as a difference")
    return errors


def main() -> int:
    errors = self_test() + check_declaration(load())
    for error in errors:
        print(f"FAIL: {error}")
    if errors:
        return 1
    print("levels parity: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
