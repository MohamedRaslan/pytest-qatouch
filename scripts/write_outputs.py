#!/usr/bin/env python
"""Turn the plugin's summary file into action outputs and a job summary.

Reads the JSON that ``--qatouch-summary-file`` wrote, appends ``key=value``
lines to ``$GITHUB_OUTPUT`` and a short table to ``$GITHUB_STEP_SUMMARY``. It
runs after pytest, so it must never fail the step on its own: a missing file
just means "no summary", and the step's exit code comes from pytest.
"""

from __future__ import annotations

import json
import os
import pathlib
import sys

FIELDS = ("run_key", "pass_rate", "status", "summary")


def read(path: pathlib.Path) -> dict:
    """The summary document, or an empty one when it was not written."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_outputs(values: dict[str, str]) -> None:
    target = os.environ.get("GITHUB_OUTPUT")
    lines = [f"{name}={value}" for name, value in values.items()]
    if not target:
        print("\n".join(lines))
        return
    with open(target, "a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def write_summary(document: dict, path: pathlib.Path) -> None:
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if not target:
        return
    status = document.get("status", "unknown")
    run_key = document.get("run_key") or "-"
    pass_rate = document.get("pass_rate")
    counts = document.get("counts") or {}
    lines = [
        "### QA Touch",
        "",
        "| | |",
        "| --- | --- |",
        f"| status | `{status}` |",
        f"| run | `{run_key}` |",
        f"| pushed | {document.get('pushed', 0)} |",
        f"| pass rate | {'-' if pass_rate is None else f'{pass_rate}%'} |",
        f"| counts | {', '.join(f'{k}: {v}' for k, v in sorted(counts.items())) or '-'} |",
        f"| summary file | `{path}` |",
        "",
    ]
    if document.get("error"):
        lines.insert(4, f"| error | {document['error']} |")
    with open(target, "a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def main(argv: list[str]) -> int:
    path = pathlib.Path(argv[1] if len(argv) > 1 else "qatouch-summary.json")
    document = read(path)
    pass_rate = document.get("pass_rate")
    values = {
        "run_key": str(document.get("run_key") or ""),
        "pass_rate": "" if pass_rate is None else str(pass_rate),
        "status": str(document.get("status") or "unknown"),
        "summary": str(path),
    }
    write_outputs(values)
    write_summary(document, path)
    print(f"QA Touch: {values['status']}, run {values['run_key'] or '-'}, pass rate {values['pass_rate'] or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
