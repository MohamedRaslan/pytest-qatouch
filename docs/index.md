# pytest-qatouch

A pytest plugin that sends your test results to QA Touch: each test says which
case it covers, the plugin creates the test run, pushes one result per test, and
can fail the session when the run is not green.

[![Built on pyqatouch, the QA Touch client and CLI](assets/built-on-pyqatouch.png)](https://mohamedraslan.github.io/pyqatouch/)

It talks to QA Touch through [pyqatouch](https://mohamedraslan.github.io/pyqatouch/),
the Python client and CLI underneath, so it inherits the pagination, the retries
and the rate limiter rather than keeping its own copy of the API.

## Install

```shell
pip install pytest-qatouch
```

Python 3.11 or newer. The pyqatouch-backed plugin is 1.0 and later.

## Thirty seconds

```ini
# pytest.ini
[pytest]
qatouch = true
qatouch-project-key = ACME
qatouch-testrun-key = vw8Ml
```

```python
import pytest

@pytest.mark.qatouch(TR=12)      # TR= and the case number
def test_checkout():
    assert True
```

`pytest` now pushes one result per marked test into run `vw8Ml` and prints the
run's pass rate.

![pytest running four marked tests: the plugin creates the run, pushes four results and prints 100%](https://raw.githubusercontent.com/MohamedRaslan/pytest-qatouch/main/docs/assets/plugin-run.gif)

The domain and the API token come from the environment:

```shell
export QATOUCH_DOMAIN=acme          # acme.qatouch.com -> acme
export QATOUCH_API_TOKEN=...        # QA Touch: User menu, Edit profile, Generate API Key
```

## In CI

Nothing special: install the plugin, pass the options, run pytest.

```yaml
- run: pip install pytest-qatouch && pytest --qatouch=true --qatouch-fail-on-red=true
  env:
    QATOUCH_DOMAIN: ${{ secrets.QATOUCH_DOMAIN }}
    QATOUCH_API_TOKEN: ${{ secrets.QATOUCH_API_TOKEN }}
```

Add `--qatouch-project-key`, `--qatouch-assign-to` and `--qatouch-milestone`
when the job creates the run, or `--qatouch-testrun-key` to report into one that
already exists.

There is also a composite action, [`MohamedRaslan/pytest-qatouch@v1`](action.md),
which runs the same pytest and adds a job summary and `run_key` / `pass_rate` /
`status` outputs. It is a convenience; the flags above do the same work.

## Where to go next

- [Configuration](configuration.md) for every option, the ini keys and the
  environment fallback.
- [The GitHub Action](action.md) to run pytest and push the results in one step
  of a workflow.
- [Limits](limits.md) for what QA Touch will not do, so nothing is planned
  around it.
