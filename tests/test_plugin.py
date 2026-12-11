"""The session-finish path, without pytest's machinery or a network."""

from __future__ import annotations

import typing

import pytest

from pytest_qatouch.config import QatouchConfig
from pytest_qatouch.plugin import COLLECTOR_ATTR, PUBLISHER_ATTR, pytest_sessionfinish
from pytest_qatouch.qatouch import PublishReport, QatouchPublisher
from pytest_qatouch.results import ResultCollector


class FakeTerminal:
    def __init__(self) -> None:
        self.lines: list[str] = []

    def write_line(self, text: str) -> None:
        self.lines.append(text)


class FakePluginManager:
    def __init__(self, terminal: FakeTerminal) -> None:
        self.terminal = terminal

    def get_plugin(self, name: str) -> FakeTerminal | None:
        return self.terminal if name == "terminalreporter" else None


class FakeSession:
    def __init__(self, publisher: typing.Any, collector: typing.Any) -> None:
        self.terminal = FakeTerminal()
        self.config = type(
            "Config",
            (),
            {
                "pluginmanager": FakePluginManager(self.terminal),
                PUBLISHER_ATTR: publisher,
                COLLECTOR_ATTR: collector,
            },
        )()
        self.exitstatus = 0


class FakeResults:
    def __init__(self) -> None:
        self.calls: list[dict[str, typing.Any]] = []

    def push_results(self, project: str, run: str, results: list, **kwargs: typing.Any) -> None:
        self.calls.append({"project": project, "run": run, "results": results, **kwargs})


class FakeFlows:
    def __init__(self) -> None:
        self.created: list[tuple[str, str, typing.Any]] = []

    def create_run_from_filter(
        self,
        project: str,
        name: str,
        case_filter: typing.Any,
        **targets: typing.Any,
    ) -> typing.Any:
        from pyqatouch import FlowPlan

        self.created.append((project, name, case_filter))
        self.targets = targets
        return FlowPlan(action="create_run", project_key=project, run_key="NEW1", created=True)

    def report_run(self, project: str, run: str) -> dict[str, typing.Any]:
        return {"pass_rate": 50.0, "counts": {"passed": 1, "failed": 1}}


class FakeClient:
    def __init__(self) -> None:
        self.results = FakeResults()
        self.flows = FakeFlows()
        self.closed = False

    def close(self) -> None:
        self.closed = True


def make_config(**overrides: typing.Any) -> QatouchConfig:
    base = {
        "enabled": True,
        "domain": "acme",
        "api_token": "token",
        "project_key": "L6df",
        "testrun_key": "M5Rd",
        "testrun_name": "pytest run {date}",
        "case_filter": "mode=automation",
        "auto_testrun": False,
        "fail_on_red": False,
        "comments": "from pytest",
        "identifier": "code",
    }
    base.update(overrides)
    return QatouchConfig(**base)


def test_results_are_pushed_into_the_configured_run() -> None:
    client = FakeClient()
    publisher = QatouchPublisher(make_config(), client=client)
    collector = ResultCollector()
    collector.add(1, "passed")
    collector.add(2, "failed")
    session = FakeSession(publisher, collector)

    pytest_sessionfinish(session, 0)

    assert client.results.calls[0]["run"] == "M5Rd"
    assert client.results.calls[0]["results"] == [("TR0001", "passed"), ("TR0002", "failed")]
    assert client.closed is True
    assert any("pushed 2 result(s) to run M5Rd" in line for line in session.terminal.lines)


def test_the_run_is_created_when_no_key_is_configured() -> None:
    client = FakeClient()
    publisher = QatouchPublisher(make_config(testrun_key=None, auto_testrun=True), client=client)
    collector = ResultCollector()
    collector.add(1, "passed")
    session = FakeSession(publisher, collector)

    pytest_sessionfinish(session, 0)

    assert client.flows.created[0][0] == "L6df"
    assert client.flows.created[0][2].mode == "automation"
    assert client.results.calls[0]["run"] == "NEW1"
    assert any("(created)" in line for line in session.terminal.lines)


def test_nothing_is_pushed_when_no_test_is_marked() -> None:
    client = FakeClient()
    publisher = QatouchPublisher(make_config(), client=client)
    session = FakeSession(publisher, ResultCollector())

    pytest_sessionfinish(session, 0)

    assert client.results.calls == []
    assert any("nothing pushed" in line for line in session.terminal.lines)


def test_fail_on_red_turns_a_green_session_red() -> None:
    client = FakeClient()
    publisher = QatouchPublisher(make_config(fail_on_red=True), client=client)
    collector = ResultCollector()
    collector.add(1, "passed")
    session = FakeSession(publisher, collector)

    pytest_sessionfinish(session, 0)

    assert session.exitstatus == pytest.ExitCode.TESTS_FAILED


def test_a_push_failure_does_not_hide_the_test_result() -> None:
    class Exploding:
        def push_results(self, *args: typing.Any, **kwargs: typing.Any) -> None:
            raise RuntimeError("QA Touch is down")

    client = FakeClient()
    client.results = Exploding()
    publisher = QatouchPublisher(make_config(), client=client)
    collector = ResultCollector()
    collector.add(1, "passed")
    session = FakeSession(publisher, collector)

    pytest_sessionfinish(session, 0)

    assert any("could not push" in line for line in session.terminal.lines)


# ------------------------------------------------------------ summary file
def read_summary(path: typing.Any) -> dict[str, typing.Any]:
    import json

    return json.loads(open(path, encoding="utf-8").read())


def test_the_summary_file_records_the_run(tmp_path: typing.Any) -> None:
    target = tmp_path / "qatouch.json"
    publisher = QatouchPublisher(make_config(summary_file=str(target)), client=FakeClient())
    collector = ResultCollector()
    collector.add(1, "passed")
    collector.add(2, "failed")

    pytest_sessionfinish(FakeSession(publisher, collector), 0)

    summary = read_summary(target)
    assert summary["status"] == "pushed"
    assert summary["project"] == "L6df"
    assert summary["run_key"] == "M5Rd"
    assert summary["created_run"] is False
    assert summary["pushed"] == 2
    assert summary["pass_rate"] == 50.0
    assert summary["green"] is False
    assert summary["counts"] == {"passed": 1, "failed": 1}


def test_the_summary_file_is_written_when_nothing_was_marked(tmp_path: typing.Any) -> None:
    target = tmp_path / "qatouch.json"
    publisher = QatouchPublisher(make_config(summary_file=str(target)), client=FakeClient())

    pytest_sessionfinish(FakeSession(publisher, ResultCollector()), 0)

    summary = read_summary(target)
    assert summary["status"] == "no-results"
    assert summary["pushed"] == 0


def test_the_summary_file_records_a_failed_push(tmp_path: typing.Any) -> None:
    class Exploding:
        def push_results(self, *args: typing.Any, **kwargs: typing.Any) -> None:
            raise RuntimeError("QA Touch is down")

    target = tmp_path / "qatouch.json"
    client = FakeClient()
    client.results = Exploding()
    publisher = QatouchPublisher(make_config(summary_file=str(target)), client=client)
    collector = ResultCollector()
    collector.add(1, "passed")

    pytest_sessionfinish(FakeSession(publisher, collector), 0)

    summary = read_summary(target)
    assert summary["status"] == "error"
    assert "QA Touch is down" in summary["error"]


def test_a_summary_directory_is_created(tmp_path: typing.Any) -> None:
    target = tmp_path / "reports" / "qatouch.json"
    publisher = QatouchPublisher(make_config(summary_file=str(target)), client=FakeClient())
    collector = ResultCollector()
    collector.add(1, "passed")

    pytest_sessionfinish(FakeSession(publisher, collector), 0)

    assert target.exists()


def test_an_unwritable_summary_does_not_change_the_session(
    tmp_path: typing.Any, capsys: typing.Any
) -> None:
    blocker = tmp_path / "blocked"
    blocker.write_text("not a directory", encoding="utf-8")
    publisher = QatouchPublisher(
        make_config(summary_file=str(blocker / "qatouch.json")), client=FakeClient()
    )
    collector = ResultCollector()
    collector.add(1, "passed")
    session = FakeSession(publisher, collector)

    pytest_sessionfinish(session, 0)

    assert session.exitstatus == 0
    assert "could not write the summary file" in capsys.readouterr().out


def test_no_summary_is_written_when_the_option_is_unset(tmp_path: typing.Any) -> None:
    publisher = QatouchPublisher(make_config(), client=FakeClient())
    collector = ResultCollector()
    collector.add(1, "passed")

    pytest_sessionfinish(FakeSession(publisher, collector), 0)

    assert list(tmp_path.iterdir()) == []


def test_the_boolean_options_parse_as_bare_flags() -> None:
    """`--qatouch-fail-on-red` is documented as a flag, so it must work bare.

    It used to be a value option, so `pytest --qatouch-fail-on-red` stopped with
    "expected one argument" instead of turning the gate on.
    """
    from _pytest.config.argparsing import Parser

    from pytest_qatouch.plugin import pytest_addoption

    parser = Parser()
    pytest_addoption(parser)

    assert getattr(parser.parse(["--qatouch-fail-on-red"]), "qatouch-fail-on-red") == "true"
    assert getattr(parser.parse(["--qatouch"]), "qatouch") == "true"
    assert getattr(parser.parse(["--qatouch-auto-testrun"]), "qatouch-auto-testrun") == "true"
    assert (
        getattr(parser.parse(["--qatouch-fail-on-red=false"]), "qatouch-fail-on-red") == "false"
    )
    assert getattr(parser.parse([]), "qatouch-fail-on-red") is None
