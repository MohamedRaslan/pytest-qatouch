"""Collect test outcomes and turn them into QA Touch results.

Kept separate from the plugin so it can be tested without pytest's machinery:
give it a marker and an outcome, get a ``(case, status)`` pair back.
"""

from __future__ import annotations

import typing
from dataclasses import dataclass, field

#: JUnit-ish outcome -> QA Touch status name.
OUTCOME_STATUS: dict[str, str] = {
    "passed": "passed",
    "failed": "failed",
    "error": "failed",
    "skipped": "blocked",
    "xfailed": "passed",
    "xpassed": "failed",
}

#: Marker keyword -> the case identifier it carries.
MARKER_KEYS = ("TR", "tr", "case", "case_code", "qatouch")


class MissingQatouchData(Exception):
    """The marker or the configuration did not carry what the plugin needs."""


class WrongQatouchStatus(Exception):
    """The outcome cannot be mapped to a QA Touch status."""


@dataclass
class ResultCollector:
    """Every result the session produced, in order."""

    results: list[tuple[str, str]] = field(default_factory=list)
    skipped_without_marker: int = 0

    def __len__(self) -> int:
        return len(self.results)

    def add(self, case: typing.Any, outcome: str) -> None:
        """Record one test outcome."""
        identifier = normalise_case(case)
        status = OUTCOME_STATUS.get(outcome)
        if status is None:
            raise WrongQatouchStatus(
                f"{outcome!r} is not a pytest outcome the plugin can map "
                f"(expected one of {sorted(OUTCOME_STATUS)})"
            )
        self.results.append((identifier, status))

    def add_from_marker(self, marker: typing.Any, outcome: str) -> None:
        """Record a result from a ``@pytest.mark.qatouch(...)`` marker."""
        self.add(case_from_marker(marker), outcome)


def case_from_marker(marker: typing.Any) -> str:
    """The case identifier carried by a marker, whatever it was called."""
    kwargs = dict(getattr(marker, "kwargs", {}) or {})
    for key in MARKER_KEYS:
        if key in kwargs:
            return normalise_case(kwargs[key])
    args = list(getattr(marker, "args", []) or [])
    if args:
        return normalise_case(args[0])
    raise MissingQatouchData(
        "the qatouch marker needs a case, e.g. @pytest.mark.qatouch(TR=28)"
    )


def normalise_case(value: typing.Any) -> str:
    """``28``, ``"28"``, ``"TR0028"`` and ``"TR28"`` all become ``"TR0028"``."""
    text = str(value).strip()
    if not text:
        raise MissingQatouchData("the qatouch marker carries an empty case")
    if isinstance(value, bool):
        raise MissingQatouchData("a boolean is not a QA Touch case")
    digits = text[2:] if text.upper().startswith("TR") else text
    if not digits.isdigit():
        raise MissingQatouchData(
            f"{value!r} is not a QA Touch case code; pass the number, e.g. TR=28"
        )
    return f"TR{int(digits):04d}"


__all__ = [
    "MARKER_KEYS",
    "OUTCOME_STATUS",
    "MissingQatouchData",
    "ResultCollector",
    "WrongQatouchStatus",
    "case_from_marker",
    "normalise_case",
]
