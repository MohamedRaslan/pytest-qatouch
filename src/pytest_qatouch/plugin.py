"""The pytest hooks: options, collection, and the push at the end."""

from __future__ import annotations

import json
import os
import typing

import pytest

from pytest_qatouch.config import OPTIONS, QatouchConfig
from pytest_qatouch.qatouch import QatouchPublisher
from pytest_qatouch.results import ResultCollector

MARKER = "qatouch"
PUBLISHER_ATTR = "_qatouch_publisher"
COLLECTOR_ATTR = "_qatouch_results"
SUMMARY_VERSION = 1


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("qatouch")

    def add(name: str, help_text: str, flag: bool = False) -> None:
        ini_name, default = OPTIONS[name]
        extra: dict[str, typing.Any] = {"nargs": "?", "const": "true"} if flag else {}
        group.addoption(
            f"--{name}",
            action="store",
            dest=name,
            default=None,
            help=help_text,
            **extra,
        )
        parser.addini(ini_name, default=default, help=help_text)

    add("qatouch", "Enable the plugin (true/false); the command line wins over pytest.ini", flag=True)
    add("qatouch-subdomain", "Your QA Touch domain, e.g. acme or acme.qatouch.com")
    add("qatouch-api-token", "Your QA Touch api-token")
    add("qatouch-project-key", "The QA Touch project key")
    add("qatouch-testrun-key", "An existing test run key to report into")
    add(
        "qatouch-testrun-name",
        "Title for the run the plugin creates; {date}, {time} and {datetime} are filled in",
    )
    add(
        "qatouch-filter",
        "Case filter for the run the plugin creates, e.g. 'mode=automation tag=smoke'",
    )
    add(
        "qatouch-auto-testrun",
        "Create the test run when no --qatouch-testrun-key is given (default: on)",
        flag=True,
    )
    add(
        "qatouch-fail-on-red",
        "Make the pytest session fail when the QA Touch run is not fully green",
        flag=True,
    )
    add("qatouch-comments", "Comment stored with every pushed result")
    add(
        "qatouch-identifier",
        "How cases are identified when pushing: code (default), tr or key",
    )
    add(
        "qatouch-summary-file",
        "Write the run key, the pass rate and the counts to this JSON file",
    )
    add(
        "qatouch-assign-to",
        "User key the created run is assigned to; QA Touch refuses a run with none",
    )
    add(
        "qatouch-milestone",
        "Milestone key the created run belongs to; QA Touch refuses a run with none",
    )


def write_summary(path: str | None, payload: dict[str, typing.Any]) -> None:
    """Write the run's outcome as JSON, for a CI step that reads it next.

    Nothing here is allowed to change the test result, so a directory that
    cannot be written is reported and ignored.
    """
    if not path:
        return
    document = {"version": SUMMARY_VERSION, **payload}
    try:
        directory = os.path.dirname(os.path.abspath(path))
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(document, handle, indent=2, sort_keys=True)
            handle.write("\n")
    except OSError as exc:  # pragma: no cover - a broken workspace
        print(f"pytest-qatouch: could not write the summary file: {exc}")


def summary_of(publisher: QatouchPublisher, report: typing.Any) -> dict[str, typing.Any]:
    """The summary document for a finished push."""
    results = report.results or {}
    return {
        "status": "pushed",
        "project": publisher.config.project_key,
        "run_key": report.run_key,
        "created_run": report.created_run,
        "pushed": report.pushed,
        "green": report.green,
        "pass_rate": results.get("pass_rate"),
        "counts": results.get("counts") or {},
    }


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        f"{MARKER}(TR): the QA Touch case this test reports to, e.g. "
        "@pytest.mark.qatouch(TR=28)",
    )
    settings = QatouchConfig.from_pytest(config)
    if not settings.enabled:
        return
    settings.validate()
    setattr(config, PUBLISHER_ATTR, QatouchPublisher(settings))
    setattr(config, COLLECTOR_ATTR, ResultCollector())


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> typing.Any:
    outcome = yield
    report = outcome.get_result()
    collector = getattr(item.config, COLLECTOR_ATTR, None)
    marker = item.get_closest_marker(MARKER)
    if collector is None or marker is None:
        return
    if report.when == "call":
        collector.add_from_marker(marker, report.outcome)
    elif report.when in ("setup", "teardown") and report.outcome != "passed":
        collector.add_from_marker(marker, report.outcome)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    publisher: QatouchPublisher | None = getattr(session.config, PUBLISHER_ATTR, None)
    collector: ResultCollector | None = getattr(session.config, COLLECTOR_ATTR, None)
    if publisher is None or collector is None:
        return

    terminal = session.config.pluginmanager.get_plugin("terminalreporter")
    try:
        if not len(collector):
            if terminal:
                terminal.write_line(
                    "pytest-qatouch: no test carried a qatouch marker, nothing pushed"
                )
            write_summary(
                publisher.config.summary_file,
                {"status": "no-results", "project": publisher.config.project_key, "pushed": 0},
            )
            return
        report = publisher.publish(collector)
    except Exception as exc:  # noqa: BLE001 - a plugin must not hide the test result
        if terminal:
            terminal.write_line(f"pytest-qatouch: could not push the results: {exc}")
        write_summary(
            publisher.config.summary_file,
            {"status": "error", "error": str(exc), "project": publisher.config.project_key},
        )
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        return
    finally:
        publisher.close()

    write_summary(publisher.config.summary_file, summary_of(publisher, report))

    if terminal:
        terminal.write_line(
            "\npytest-qatouch: pushed "
            f"{report.pushed} result(s) to run {report.run_key}"
            + (" (created)" if report.created_run else "")
        )
        if report.results:
            terminal.write_line(
                f"pytest-qatouch: run {report.run_key} is at "
                f"{report.results.get('pass_rate')}% "
                f"({report.results.get('counts')})"
            )
    if publisher.config.fail_on_red and not report.green:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
