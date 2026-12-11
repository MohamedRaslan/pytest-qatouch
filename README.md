# pytest-qatouch

A pytest plugin that sends your results to QA Touch: mark each test with the case it covers, and the plugin creates the run, pushes one result per test and reports the pass rate.

<img src="https://raw.githubusercontent.com/MohamedRaslan/pytest-qatouch/main/docs/assets/plugin-run.gif" width="760" alt="pytest-qatouch in a terminal: four marked tests run against pyqatouch's local fake, the plugin creates run r0021, pushes four results and the run reads 100%">

[![PyPI version](https://img.shields.io/pypi/v/pytest-qatouch)](https://pypi.org/project/pytest-qatouch/)
[![Tests and lint](https://github.com/MohamedRaslan/pytest-qatouch/actions/workflows/code-test.yml/badge.svg)](https://github.com/MohamedRaslan/pytest-qatouch/actions/workflows/code-test.yml)
[![Docs site](https://github.com/MohamedRaslan/pytest-qatouch/actions/workflows/docs.yml/badge.svg)](https://mohamedraslan.github.io/pytest-qatouch/)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)](https://github.com/MohamedRaslan/pytest-qatouch/blob/main/setup.py)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/MohamedRaslan/pytest-qatouch/blob/main/LICENSE)

[![Built on pyqatouch, the QA Touch client and CLI](https://raw.githubusercontent.com/MohamedRaslan/pytest-qatouch/main/docs/assets/built-on-pyqatouch.png)](https://github.com/MohamedRaslan/pyqatouch) · [pyqatouch's docs](https://mohamedraslan.github.io/pyqatouch/)

## Install

```shell
pip install pytest-qatouch
```

Python 3.11 or newer. It installs [pyqatouch](https://github.com/MohamedRaslan/pyqatouch),
which is what talks to the API.

## Quick start

Three things: two environment variables, five `pytest.ini` keys, and one marker
on a test.

```shell
export QATOUCH_DOMAIN=acme          # acme.qatouch.com -> acme
export QATOUCH_API_TOKEN=...        # User menu -> Edit profile -> Generate API Key
```

```ini
# pytest.ini

[pytest]
qatouch = true
qatouch-project-key = PAY
qatouch-filter = mode=automation
qatouch-assign-to = U1
qatouch-milestone = REL1
```

```python
from pytest_qatouch import TR


@TR(12)  # the QA Touch case number
def test_checkout():
    assert True
```

```shell
pytest
```

That creates a run in the `PAY` project holding your automation cases, pushes
one result per marked test, and prints the run key and the pass rate. Add
`--qatouch-fail-on-red` to make the session fail when the run is not fully
green. To report into a run that already exists instead, set
`qatouch-testrun-key` and the plugin creates nothing.

`qatouch-assign-to` and `qatouch-milestone` are not optional for a run the
plugin creates: QA Touch refuses a run with neither.

## What you get

- Push every marked result to a QA Touch test run at the end of the session.
- **Create the test run automatically** from a case filter, so a pipeline needs
  no manual step in the QA Touch UI.
- **Fail the session when QA Touch says the run is red** (`--qatouch-fail-on-red`),
  so a green pytest does not hide a failed QA Touch run.
- One client for everything: the plugin uses [pyqatouch](https://github.com/MohamedRaslan/pyqatouch),
  so it inherits its pagination, retries, rate limiting and status resolution.
- Configure it from the command line or from `pytest.ini`, and turn it off from
  the command line even when the ini file enables it.
- **A reusable GitHub Action**: one `uses:` line runs pytest, creates the run,
  pushes the results and reports the run key and pass rate back to the job. See
  [In CI](https://mohamedraslan.github.io/pytest-qatouch/action/).

## Marking tests

Mark the tests that map to a QA Touch case:

```python
from pytest_qatouch import TR


@TR(10)
def test_for_testcase_number0010():
    assert True


@TR(9)
def test_for_testcase_number0009():
    assert False
```

`TR(9)`, `TR("9")`, `TR("TR0009")` and `pytest.mark.qatouch(TR=9)` all mean the
same case. Parameterised tests work the same way:

```python
import pytest
from pytest_qatouch import TR


@pytest.mark.parametrize(
    "num1,num2",
    [
        (9, 8),
        pytest.param(8, 10, marks=TR(2)),
        pytest.param(0, 10, marks=TR(10)),
        pytest.param(1, 4, marks=TR(9)),
    ],
)
def test_sum_greater_than10(num1, num2):
    assert num1 + num2 >= 10
```

Outcomes map to QA Touch statuses like this:

| pytest | QA Touch |
| --- | --- |
| passed | passed |
| failed, error | failed |
| skipped, xfail | blocked |

Tests without a marker are left alone.

## Configuration

Every option works as a command line flag and as a `pytest.ini` key. The
command line wins over the ini file, and `--qatouch=false` turns the plugin off
even when the ini file enables it.

| command line | pytest.ini | meaning |
| --- | --- | --- |
| `--qatouch` | `qatouch` | enable the plugin (`true`/`false`) |
| `--qatouch-subdomain` | `qatouch-subdomain` | your domain, `acme` or `acme.qatouch.com` |
| `--qatouch-api-token` | `qatouch-api-token` | the api-token from your QA Touch profile |
| `--qatouch-project-key` | `qatouch-project-key` | the project key |
| `--qatouch-testrun-key` | `qatouch-testrun-key` | an existing run to report into |
| `--qatouch-testrun-name` | `qatouch-testrun-name` | title for a run the plugin creates; `{date}`, `{time}` and `{datetime}` are filled in |
| `--qatouch-filter` | `qatouch-filter` | which cases the created run contains, default `mode=automation` |
| `--qatouch-auto-testrun` | `qatouch-auto-testrun` | create a run when no test run key is given (default on) |
| `--qatouch-fail-on-red` | `qatouch-fail-on-red` | exit non-zero when the QA Touch run is not fully green |
| `--qatouch-comments` | `qatouch-comments` | comment stored with every result |
| `--qatouch-identifier` | `qatouch-identifier` | how cases are addressed: `code` (default), `tr`, `key`. The marker keyword is always `TR`, whatever this says |
| `--qatouch-assign-to` | `qatouch-assign-to` | user key the created run is assigned to. QA Touch refuses a run with no assignee, so a run the plugin creates needs this or an existing `--qatouch-testrun-key` |
| `--qatouch-summary-file` | `qatouch-summary-file` | write the run key, the pass rate and the counts to a JSON file, for a later CI step |
| `--qatouch-milestone` | `qatouch-milestone` | milestone key for the created run. QA Touch refuses a run with no milestone |

### pytest.ini

The keys go in the normal `[pytest]` section; a `[qatouch]` section of its own
is not read by pytest.

```ini
[pytest]
qatouch = true
qatouch-subdomain = acme
qatouch-api-token = 4f9d...
qatouch-project-key = L6df
qatouch-testrun-key = M5Rd
```

### Let the plugin create the run

Drop `--qatouch-testrun-key` and the plugin builds a run for you:

```shell
pytest --qatouch=true \
    --qatouch-subdomain=acme --qatouch-api-token=... --qatouch-project-key=L6df \
    --qatouch-testrun-name="CI {date} {time}" \
    --qatouch-filter="mode=automation tag=smoke"
```

The filter is the same language as `pyqatouch flows create-run`:

| token | meaning |
| --- | --- |
| `module=M1` | module key or name (repeatable) |
| `mode=automation` | automation or manual cases |
| `requirement=R1` | requirement key |
| `title~checkout` | substring of the title or description |
| `tag=smoke` | tag the case must carry (repeatable) |
| `status=untested` | case status to keep |
| `key=C1` | explicit case key |
| `limit=50` | stop after this many cases |

One module with no other conditions is a single API call; anything else is
resolved to case keys first. If the filter matches nothing the plugin says so
and pushes nothing rather than creating an empty run.

### Environment variables

The connection options are required whenever the plugin is on, and pytest stops
with a usage error that names any that are missing. `QATOUCH_DOMAIN` and
`QATOUCH_API_TOKEN` fill in `--qatouch-subdomain` and `--qatouch-api-token`
when the option itself is empty, so a CI job never has to put the token on a
command line:

```yaml
- run: pytest --qatouch=true --qatouch-project-key="$QATOUCH_PROJECT"
  env:
    QATOUCH_DOMAIN: ${{ secrets.QATOUCH_DOMAIN }}
    QATOUCH_API_TOKEN: ${{ secrets.QATOUCH_API_TOKEN }}
```

An explicit option always wins over the environment. The project key has no
environment variable: it names the one project the run belongs to, so it stays
visible on the command line.

These are read by `pyqatouch` underneath, and apply to the plugin as well:

| variable | default | what it does |
| --- | --- | --- |
| `QATOUCH_BASE_URL` | `https://api.qatouch.com/api/v1/` | where requests go; point it at a local fake |
| `QATOUCH_RATE_LIMIT` | `50` | client-side requests per minute, `0` turns it off |
| `PYQATOUCH_ENABLE_LOGGING`, `PYQATOUCH_LOG_LEVEL` | off, `INFO` | client logging |

The full list is in the
[pyqatouch configuration reference](https://github.com/MohamedRaslan/pyqatouch/blob/main/docs/configuration.md).

## In CI

One step, with the action this repository ships:

```yaml
- uses: MohamedRaslan/pytest-qatouch@v1
  with:
    domain: ${{ secrets.QATOUCH_DOMAIN }}
    api-token: ${{ secrets.QATOUCH_API_TOKEN }}
    project-key: ${{ vars.QATOUCH_PROJECT }}
    run-name: "CI ${{ github.ref_name }} #${{ github.run_number }}"
    filter: mode=automation
```

The action installs pytest, `pyqatouch` and the plugin, runs pytest with the
right options, creates the run, pushes the results and writes a job summary.

| input | default | what it does |
| --- | --- | --- |
| `domain`, `api-token`, `project-key` | required | the QA Touch connection |
| `testrun-key` | empty | report into an existing run instead of creating one |
| `run-name` | `GitHub Actions {date} {time}` | title of the run it creates |
| `filter` | `mode=automation` | which cases the run contains |
| `identifier` | `code` | how cases are identified when pushing |
| `comments` | the plugin default | comment stored with every result |
| `fail-on-red` | `false` | fail the step when the QA Touch run is not green |
| `args` | empty | extra pytest arguments, e.g. `-m smoke tests/` |
| `working-directory` | `.` | where to run pytest |
| `python-version` | `3.12` | Python for the job |
| `requirements` | empty | anything to install first, e.g. `-r requirements.txt -e .` |
| `pyqatouch-version` | empty | pin `pyqatouch`; empty takes PyPI, then git |
| `pyqatouch-ref` | `main` | git ref used while PyPI has no release |
| `pytest-qatouch-version` | empty | pin the plugin; empty installs the one the action ships |

Outputs: `run_key`, `pass_rate`, `status` (`pushed`, `no-results` or `error`)
and `summary`, the JSON file the plugin wrote.

```yaml
- uses: MohamedRaslan/pytest-qatouch@v1
  id: qatouch
  with:
    domain: ${{ secrets.QATOUCH_DOMAIN }}
    api-token: ${{ secrets.QATOUCH_API_TOKEN }}
    project-key: ${{ vars.QATOUCH_PROJECT }}
- run: echo "QA Touch run ${{ steps.qatouch.outputs.run_key }} at ${{ steps.qatouch.outputs.pass_rate }}%"
```

Without the action, the plugin is still a normal pytest plugin:

```yaml
- run: pytest --qatouch=true --qatouch-fail-on-red=true
  env:
    QATOUCH_DOMAIN: ${{ secrets.QATOUCH_DOMAIN }}
    QATOUCH_API_TOKEN: ${{ secrets.QATOUCH_API_TOKEN }}
```

## Upgrading from 0.2

- Python 3.11 or newer (was 3.7).
- `requests` is gone; the HTTP work moved to `pyqatouch`.
- `--qatouch` now really can be turned off from the command line when the ini
  file enables it (issue #13).
- The ini keys are read from the `[pytest]` section, not a `[qatouch]` section
  (issue #12).
- New: `--qatouch-testrun-name`, `--qatouch-filter`, `--qatouch-auto-testrun`,
  `--qatouch-fail-on-red`, `--qatouch-comments`, `--qatouch-identifier`,
  `--qatouch-summary-file` (the run key and pass rate as JSON, for CI).
- `from pytest_qatouch import qatouch` still works, and `qatouch.TR(n)` is now
  the same helper as `from pytest_qatouch import TR`.

## Development

```shell
python -m venv .venv && . .venv/bin/activate
pip install -e .[dev]
pytest
```

The suite never touches the network: the plugin's push path is tested against a
fake `pyqatouch` client, and the option wiring is tested through `pytester`.

To run it against a real API without an account, clone
[pyqatouch](https://github.com/MohamedRaslan/pyqatouch) and start its local fake
(`uv run python -m pyqatouch.fake --port 8080`), then point `QATOUCH_BASE_URL`
at `http://127.0.0.1:8080/api/v1/`. The fake is part of that repository, not of
the installed package.

## Issues

If you encounter any problems, please
[file an issue](https://github.com/MohamedRaslan/pytest-qatouch/issues) with the
pytest output and the plugin version.
