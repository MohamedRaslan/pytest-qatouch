"""Settings precedence, without a pytest run in the way."""

from __future__ import annotations

import datetime as dt
import typing

import pytest

from pytest_qatouch.config import QatouchConfig


class FakeConfig:
    """Just the two lookups QatouchConfig uses."""

    def __init__(self, options: dict[str, str] | None = None, ini: dict[str, str] | None = None):
        self.options = options or {}
        self.ini = ini or {}

    def getoption(self, name: str) -> typing.Any:
        return self.options.get(name)

    def getini(self, name: str) -> typing.Any:
        return self.ini.get(name, "")


def test_disabled_by_default() -> None:
    assert QatouchConfig.from_pytest(FakeConfig()).enabled is False


def test_the_command_line_beats_the_ini_file() -> None:
    config = FakeConfig(options={"qatouch": "false"}, ini={"qatouch": "true"})

    assert QatouchConfig.from_pytest(config).enabled is False


def test_the_ini_file_enables_the_plugin() -> None:
    config = FakeConfig(ini={"qatouch": "True", "qatouch-testrun-key": "M5Rd"})

    settings = QatouchConfig.from_pytest(config)

    assert settings.enabled is True
    assert settings.testrun_key == "M5Rd"


def test_a_testrun_key_alone_does_not_enable_the_plugin() -> None:
    """Enabling is explicit: a key on its own is configuration, not consent."""
    config = FakeConfig(options={"qatouch-testrun-key": "M5Rd"})

    settings = QatouchConfig.from_pytest(config)

    assert settings.enabled is False
    assert settings.auto_testrun is False


def test_no_testrun_key_means_create_one() -> None:
    config = FakeConfig(options={"qatouch": "true", "qatouch-project-key": "L6df"})

    settings = QatouchConfig.from_pytest(config)

    assert settings.auto_testrun is True


def test_the_run_name_fills_in_the_date_and_time() -> None:
    config = FakeConfig(options={"qatouch-testrun-name": "Nightly {date} at {time}"})
    settings = QatouchConfig.from_pytest(config)

    assert settings.run_name(dt.datetime(2026, 12, 10, 21, 5)) == "Nightly 2026-12-10 at 21:05"


def test_validate_names_what_is_missing() -> None:
    settings = QatouchConfig.from_pytest(FakeConfig(options={"qatouch": "true"}))

    with pytest.raises(pytest.UsageError) as error:
        settings.validate()

    assert "--qatouch-subdomain" in str(error.value)
    assert "--qatouch-api-token" in str(error.value)
    assert "--qatouch-project-key" in str(error.value)


def test_the_summary_file_option_is_read() -> None:
    config = FakeConfig(options={"qatouch-summary-file": "reports/qatouch.json"})
    assert QatouchConfig.from_pytest(config).summary_file == "reports/qatouch.json"


def test_no_summary_file_by_default() -> None:
    assert QatouchConfig.from_pytest(FakeConfig()).summary_file is None


def test_the_environment_fills_in_when_the_option_is_empty(monkeypatch: typing.Any) -> None:
    """A CI job exports the credentials instead of putting them on the command line."""
    monkeypatch.setenv("QATOUCH_DOMAIN", "atomica")
    monkeypatch.setenv("QATOUCH_API_TOKEN", "from-the-environment")

    settings = QatouchConfig.from_pytest(FakeConfig(options={"qatouch-project-key": "JLGp"}))

    assert settings.domain == "atomica"
    assert settings.api_token == "from-the-environment"


def test_an_explicit_option_beats_the_environment(monkeypatch: typing.Any) -> None:
    monkeypatch.setenv("QATOUCH_DOMAIN", "from-the-environment")

    settings = QatouchConfig.from_pytest(FakeConfig(options={"qatouch-subdomain": "atomica"}))

    assert settings.domain == "atomica"


def test_the_run_targets_are_read() -> None:
    config = FakeConfig(
        options={"qatouch-assign-to": "b92R", "qatouch-milestone": "kXKe"}
    )

    settings = QatouchConfig.from_pytest(config)

    assert settings.assign_to == "b92R"
    assert settings.milestone == "kXKe"


def test_no_run_targets_by_default() -> None:
    settings = QatouchConfig.from_pytest(FakeConfig())

    assert settings.assign_to == ""
    assert settings.milestone == ""
