#!/usr/bin/env python
"""Check ``action.yml`` against the rules a composite action has to follow.

``actionlint`` lints workflows, not action metadata, so the checks that matter
for this file live here: the keys GitHub accepts, a step per shape, an output
that points at a real step, and no reference to an input that was never
declared. It runs in CI on every pull request.

    python scripts/check_action.py [action.yml]
"""

from __future__ import annotations

import pathlib
import re
import sys

import yaml

TOP_LEVEL = {"name", "description", "author", "branding", "inputs", "outputs", "runs"}
BRANDING = {"icon", "color"}
RUNS = {"using", "steps"}
STEP_KEYS = {"name", "id", "uses", "run", "shell", "env", "with", "if", "working-directory"}
INPUT_REFERENCE = re.compile(r"\$\{\{\s*inputs\.([A-Za-z0-9_-]+)\s*\}\}")
OUTPUT_REFERENCE = re.compile(
    r"^\$\{\{\s*steps\.([A-Za-z0-9_-]+)\.outputs\.([A-Za-z0-9_-]+)\s*\}\}$"
)


def check(data: dict) -> list[str]:
    errors: list[str] = []

    unknown = set(data) - TOP_LEVEL
    if unknown:
        errors.append(f"unexpected top-level keys: {sorted(unknown)}")
    for required in ("name", "description", "runs"):
        if not data.get(required):
            errors.append(f"{required} is required")

    branding = data.get("branding", {})
    if branding and set(branding) - BRANDING:
        errors.append(f"unexpected branding keys: {sorted(set(branding) - BRANDING)}")

    runs = data.get("runs") or {}
    if set(runs) - RUNS:
        errors.append(f"unexpected runs keys: {sorted(set(runs) - RUNS)}")
    if runs.get("using") != "composite":
        errors.append("runs.using must be composite")
    steps = runs.get("steps") or []
    if not steps:
        errors.append("runs.steps is empty")

    inputs = data.get("inputs") or {}
    for name, spec in inputs.items():
        if not isinstance(spec, dict) or not spec.get("description"):
            errors.append(f"input {name!r} needs a description")

    ids = set()
    for index, step in enumerate(steps):
        label = step.get("name") or step.get("id") or f"step {index + 1}"
        if set(step) - STEP_KEYS:
            errors.append(f"{label}: unexpected keys {sorted(set(step) - STEP_KEYS)}")
        if ("uses" in step) == ("run" in step):
            errors.append(f"{label}: needs exactly one of uses or run")
        if "run" in step and not step.get("shell"):
            errors.append(f"{label}: a run step needs a shell")
        if "id" in step:
            if step["id"] in ids:
                errors.append(f"{label}: duplicate step id")
            ids.add(step["id"])

    for name, spec in (data.get("outputs") or {}).items():
        value = str((spec or {}).get("value", ""))
        match = OUTPUT_REFERENCE.match(value)
        if not match:
            errors.append(f"output {name!r} must be ${{{{ steps.<id>.outputs.<name> }}}}")
        elif match.group(1) not in ids:
            errors.append(f"output {name!r} points at unknown step {match.group(1)!r}")
        if not (spec or {}).get("description"):
            errors.append(f"output {name!r} needs a description")

    text = yaml.safe_dump(data)
    for referenced in sorted(set(INPUT_REFERENCE.findall(text))):
        if referenced not in inputs:
            errors.append(f"${{{{ inputs.{referenced} }}}} is not a declared input")
    return errors


def main(argv: list[str]) -> int:
    path = pathlib.Path(argv[1] if len(argv) > 1 else "action.yml")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    errors = check(data)
    for error in errors:
        print(f"{path}: {error}")
    if errors:
        return 1
    print(f"{path}: ok ({len(data.get('inputs', {}))} inputs, {len(data['runs']['steps'])} steps)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
