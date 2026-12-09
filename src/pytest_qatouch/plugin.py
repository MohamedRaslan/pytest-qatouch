"""The pytest hooks: options, collection, and the push at the end."""

from __future__ import annotations

import typing

import pytest

from pytest_qatouch.config import OPTIONS, QatouchConfig
from pytest_qatouch.qatouch import QatouchPublisher
from pytest_qatouch.results import ResultCollector

MARKER = "qatouch"
PUBLISHER_ATTR = "_qatouch_publisher"
COLLECTOR_ATTR = "_qatouch_results"


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("qatouch")

    def add(name: str, help_text: str) -> None:
        ini_name, default = OPTIONS[name]
        group.addoption(
            f"--{name}",
            action="store",
            dest=name,
            default=None,
            help=help_text,
        )
        parser.addini(ini_name, default=default, help=help_text)

    add("qatouch", "Enable the plugin (true/false); the command line wins over pytest.ini")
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
    )
    add(
        "qatouch-fail-on-red",
        "Make the pytest session fail when the QA Touch run is not fully green",
    )
    add("qatouch-comments", "Comment stored with every pushed result")
    add(
        "qatouch-identifier",
        "How cases are identified when pushing: code (default), tr or key",
    )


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
            return
        report = publisher.publish(collector)
    except Exception as exc:  # noqa: BLE001 - a plugin must not hide the test result
        if terminal:
            terminal.write_line(f"pytest-qatouch: could not push the results: {exc}")
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        return
    finally:
        publisher.close()

    if terminal:
        terminal.write_line(
            f"pytest-qatouch: pushed {report.pushed} result(s) to run {report.run_key}"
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
