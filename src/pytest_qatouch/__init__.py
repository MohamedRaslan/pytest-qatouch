"""Pytest plugin: push test results to a QA Touch test run."""

from __future__ import annotations

__version__ = "1.0.0"

from pytest_qatouch.qatouch import TR, QatouchPublisher  # noqa: E402
from pytest_qatouch.results import ResultCollector  # noqa: E402

__all__ = ["TR", "QatouchPublisher", "ResultCollector", "__version__"]
