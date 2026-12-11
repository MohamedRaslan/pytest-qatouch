"""Kept for backwards compatibility: the constants and errors moved.

``pytest_qatouch.utils`` is imported by older test suites, so the names stay
here and point at their new home.
"""

from __future__ import annotations

from pytest_qatouch.results import (  # noqa: F401
    MissingQatouchData,
    WrongQatouchStatus,
    normalise_case,
)

QATOUCH_API_END_POINT = "https://api.qatouch.com/api/v1"

#: Outcome -> numeric status id, for anything still reading the old table.
TEST_CASE_STATUS = {"passed": 1, "skipped": 3, "failed": 5}

QATOUCH_MARK = "qatouch"


class ExpectedIntegerValue(MissingQatouchData):
    """Kept for compatibility: a non-integer case was passed."""


class QatouchRequestError(RuntimeError):
    """Kept for compatibility: the push failed."""


__all__ = [
    "QATOUCH_API_END_POINT",
    "QATOUCH_MARK",
    "TEST_CASE_STATUS",
    "ExpectedIntegerValue",
    "MissingQatouchData",
    "QatouchRequestError",
    "WrongQatouchStatus",
    "normalise_case",
]
