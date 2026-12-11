"""The QA Touch side: create the run if needed, then push the results.

Everything HTTP goes through :mod:`pyqatouch`, so the plugin inherits its
pagination, retries, rate limiting and status resolution instead of keeping its
own copy of the API.
"""

from __future__ import annotations

import typing
from dataclasses import dataclass

import pytest

from pytest_qatouch.config import QatouchConfig
from pytest_qatouch.results import ResultCollector


def TR(value: int | str) -> pytest.Mark:
    """``@TR(28)`` is shorthand for ``@pytest.mark.qatouch(TR=28)``."""
    return pytest.mark.qatouch(TR=value)


@dataclass
class PublishReport:
    """What happened, so the session can print it and gate on it."""

    run_key: str
    created_run: bool
    pushed: int
    results: dict[str, typing.Any] | None = None

    @property
    def green(self) -> bool:
        if not self.results:
            return True
        return self.results.get("pass_rate") == 100.0


class QatouchPublisher:
    """Push one session's results into QA Touch."""

    def __init__(self, config: QatouchConfig, client: typing.Any | None = None) -> None:
        self.config = config
        self._client = client

    # -- client ---------------------------------------------------------
    @property
    def client(self) -> typing.Any:
        if self._client is None:
            from pyqatouch import QATouch

            self._client = QATouch(
                domain=self.config.domain, api_token=self.config.api_token
            )
        return self._client

    def close(self) -> None:
        if self._client is not None:
            close = getattr(self._client, "close", None)
            if callable(close):
                close()

    # -- the work -------------------------------------------------------
    def create_run(self) -> str:
        """Create the run this session will report into, from the filter."""
        from pyqatouch import CaseFilter

        plan = self.client.flows.create_run_from_filter(
            self.config.project_key,
            self.config.run_name(),
            CaseFilter.parse(self.config.case_filter),
            assign_to=self.config.assign_to or None,
            release=self.config.milestone or None,
        )
        if not plan.run_key:
            raise RuntimeError(
                "QA Touch created the run but returned no test run key; "
                "set --qatouch-testrun-key instead"
            )
        return str(plan.run_key)

    def publish(self, collected: ResultCollector) -> PublishReport:
        """Create the run when needed, push every result, read the run back."""
        run_key = self.config.testrun_key
        created = False
        if not run_key:
            run_key = self.create_run()
            created = True

        if len(collected):
            self.client.results.push_results(
                self.config.project_key,
                run_key,
                list(collected.results),
                identifier=self.config.identifier,
                comments=self.config.comments,
            )

        summary = None
        try:
            summary = self.client.flows.report_run(self.config.project_key, run_key)
        except Exception:  # pragma: no cover - the report is a nicety
            summary = None
        return PublishReport(
            run_key=str(run_key),
            created_run=created,
            pushed=len(collected),
            results=summary,
        )


__all__ = ["PublishReport", "QatouchPublisher", "TR"]
