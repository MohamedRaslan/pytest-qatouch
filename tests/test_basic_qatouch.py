"""The plugin's wiring, through a real (inner) pytest run."""

from __future__ import annotations

import textwrap

import pytest

MARKED = """
    import pytest
    from pytest_qatouch import TR

    @TR(1)
    def test_one():
        assert True

    @TR(2)
    def test_two():
        assert False

    def test_three():
        assert True
"""


def test_a_missing_option_is_reported_clearly(pytester) -> None:
    pytester.makepyfile(test_marked=MARKED)

    result = pytester.runpytest(
        "--qatouch=true",
        "--qatouch-subdomain=acme",
        "--qatouch-project-key=L6df",
    )

    assert result.ret == pytest.ExitCode.USAGE_ERROR
    output = result.stdout.str() + result.stderr.str()
    assert "--qatouch-api-token" in output


def test_the_plugin_stays_out_of_the_way_when_disabled(pytester) -> None:
    pytester.makepyfile(test_marked=MARKED)
    pytester.makeini(
        textwrap.dedent(
            """
            [pytest]
            qatouch = true
            qatouch-subdomain = acme
            qatouch-api-token = token
            qatouch-project-key = L6df
            qatouch-testrun-key = M5Rd
            """
        )
    )

    result = pytester.runpytest("--qatouch=false")

    result.assert_outcomes(passed=2, failed=1)
    assert "pytest-qatouch" not in result.stdout.str()
