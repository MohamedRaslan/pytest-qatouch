"""Read the plugin's settings from the command line or pytest.ini.

The precedence is the one people expect: an explicit command line value wins
over the ini file, and the ini file wins over the defaults. That also fixes the
old behaviour where an ini file that enabled the plugin could not be turned off
from the command line (issue #13).
"""

from __future__ import annotations

import datetime as _dt
import os
import typing
from dataclasses import dataclass

TRUTHY = {"1", "true", "yes", "y", "on", "enabled"}
FALSY = {"0", "false", "no", "n", "off", "disabled", ""}

#: option name -> (ini name, default)
OPTIONS: dict[str, tuple[str, str]] = {
    "qatouch": ("qatouch", "false"),
    "qatouch-subdomain": ("qatouch-subdomain", ""),
    "qatouch-api-token": ("qatouch-api-token", ""),
    "qatouch-project-key": ("qatouch-project-key", ""),
    "qatouch-testrun-key": ("qatouch-testrun-key", ""),
    "qatouch-testrun-name": ("qatouch-testrun-name", "pytest run {date} {time}"),
    "qatouch-filter": ("qatouch-filter", "mode=automation"),
    "qatouch-auto-testrun": ("qatouch-auto-testrun", "false"),
    "qatouch-fail-on-red": ("qatouch-fail-on-red", "false"),
    "qatouch-comments": ("qatouch-comments", "Status changed by pytest-qatouch plugin."),
    "qatouch-identifier": ("qatouch-identifier", "code"),
    "qatouch-summary-file": ("qatouch-summary-file", ""),
    "qatouch-assign-to": ("qatouch-assign-to", ""),
    "qatouch-milestone": ("qatouch-milestone", ""),
}


def _as_flag(value: typing.Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in TRUTHY


@dataclass(frozen=True)
class QatouchConfig:
    """Everything the plugin needs, resolved once."""

    enabled: bool
    domain: str
    api_token: str
    project_key: str
    testrun_key: str | None
    testrun_name: str
    case_filter: str
    auto_testrun: bool
    fail_on_red: bool
    comments: str
    identifier: str
    summary_file: str | None = None
    assign_to: str = ""
    milestone: str = ""

    # -- building -------------------------------------------------------
    @classmethod
    def from_pytest(cls, config: typing.Any) -> QatouchConfig:
        """Read every option, command line first, then the ini file."""

        def value(name: str) -> str:
            ini_name, default = OPTIONS[name]
            from_cli = None
            try:
                from_cli = config.getoption(name)
            except (ValueError, AttributeError):  # pragma: no cover - defensive
                from_cli = None
            if from_cli not in (None, ""):
                return str(from_cli)
            try:
                from_ini = config.getini(ini_name)
            except (ValueError, AttributeError):  # pragma: no cover - defensive
                from_ini = None
            if from_ini not in (None, ""):
                return str(from_ini)
            return default

        testrun_key = value("qatouch-testrun-key").strip() or None
        auto = _as_flag(value("qatouch-auto-testrun"))
        enabled = _as_flag(value("qatouch"))
        # QA Touch's own environment variables fill in when the option is
        # empty, so a CI job never has to put the token on a command line
        domain = value("qatouch-subdomain").strip() or os.environ.get("QATOUCH_DOMAIN", "")
        api_token = value("qatouch-api-token").strip() or os.environ.get(
            "QATOUCH_API_TOKEN", ""
        )
        return cls(
            enabled=enabled,
            domain=domain,
            api_token=api_token,
            project_key=value("qatouch-project-key").strip(),
            testrun_key=testrun_key,
            testrun_name=value("qatouch-testrun-name"),
            case_filter=value("qatouch-filter"),
            auto_testrun=auto or not testrun_key,
            fail_on_red=_as_flag(value("qatouch-fail-on-red")),
            comments=value("qatouch-comments"),
            identifier=value("qatouch-identifier"),
            summary_file=value("qatouch-summary-file").strip() or None,
            assign_to=value("qatouch-assign-to").strip(),
            milestone=value("qatouch-milestone").strip(),
        )

    # -- checks ---------------------------------------------------------
    def validate(self) -> None:
        """Raise ``pytest.UsageError`` when something required is missing."""
        import pytest

        missing = [
            option
            for option, value in (
                ("--qatouch-subdomain", self.domain),
                ("--qatouch-api-token", self.api_token),
                ("--qatouch-project-key", self.project_key),
            )
            if not value
        ]
        if missing:
            raise pytest.UsageError(
                "pytest-qatouch is enabled but "
                + ", ".join(missing)
                + " is not set (command line or pytest.ini)"
            )

    # -- names ----------------------------------------------------------
    def run_name(self, now: _dt.datetime | None = None) -> str:
        """The run title, with the date and time placeholders filled in."""
        moment = now or _dt.datetime.now()
        return (
            self.testrun_name.replace("{date}", moment.strftime("%Y-%m-%d"))
            .replace("{time}", moment.strftime("%H:%M"))
            .replace("{datetime}", moment.strftime("%Y-%m-%d %H:%M"))
        )


__all__ = ["OPTIONS", "QatouchConfig"]
