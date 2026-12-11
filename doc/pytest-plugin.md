# pytest-qatouch

[pytest-qatouch](https://github.com/MohamedRaslan/pytest-qatouch) marks pytest
tests with the QA Touch case they cover, creates a test run, pushes the results
and can fail the session when the run is red. It uses pyqatouch for all the
HTTP, so it inherits pagination, retries and the rate limiter.

## Install

```shell
pip install pyqatouch pytest-qatouch
```

The pyqatouch-backed plugin is `pytest-qatouch` 1.0 and later. Older versions
of the plugin speak the API on their own and ignore every `qatouch-*` option
below.

## Try it with no account

The fake ships with pyqatouch, so the example needs no account and no network:

```shell
python -m pyqatouch.fake --port 8931 &            # the fake, with demo data
export QATOUCH_BASE_URL=http://127.0.0.1:8931/api/v1/
pytest examples/pytest-plugin
```

`examples/pytest-plugin/pytest.ini` carries every value the plugin needs, including
the assignee and the milestone a created run requires, so the command needs
nothing else on the line. The example has four tests marked
`@TR(1)`, `@TR(2)`, `@TR(11)` and `@TR(18)`, which are cases in the demo Payments
project, and one of them fails on purpose. The plugin creates a run from the
filter, pushes four results, and prints the run key and a 75% pass rate. Look at
it afterwards:

```shell
uv run pyqatouch runs list --project PAY
uv run pyqatouch runs results --project PAY --run r0021
```

A recording of exactly this, 41 seconds, is on the pyqatouch repository's
`try-it-out/demos` branch.

`QATOUCH_BASE_URL` is read by pyqatouch, which is how the plugin finds the
fake. The plugin has no base URL option of its own.

## What the plugin needs

The three connection options are required when the plugin is on, and the plugin
stops with a usage error that names the missing ones. `QATOUCH_DOMAIN` and
`QATOUCH_API_TOKEN` fill in `--qatouch-subdomain` and `--qatouch-api-token`
when the option is empty, so a CI job can export the secrets instead of putting
the token on a command line. An explicit option always wins over the
environment. `QATOUCH_BASE_URL` and `QATOUCH_RATE_LIMIT` are read by pyqatouch
as usual.

A run the plugin creates needs an assignee and a milestone, because QA Touch
rejects a run with neither: set `--qatouch-assign-to` and `--qatouch-milestone`,
or point the plugin at an existing run with `--qatouch-testrun-key`.

| option | pytest.ini key | default | when it is missing |
| --- | --- | --- | --- |
| `--qatouch` | `qatouch` | `false` | the plugin does nothing |
| `--qatouch-subdomain` | `qatouch-subdomain` | none | usage error when the plugin is on |
| `--qatouch-api-token` | `qatouch-api-token` | none | usage error when the plugin is on |
| `--qatouch-project-key` | `qatouch-project-key` | none | usage error when the plugin is on |
| `--qatouch-testrun-key` | `qatouch-testrun-key` | none | the plugin creates a run, which then needs the two below |
| `--qatouch-testrun-name` | `qatouch-testrun-name` | `pytest run {date} {time}` | the default title is used |
| `--qatouch-filter` | `qatouch-filter` | `mode=automation` | all automation cases |
| `--qatouch-auto-testrun` | `qatouch-auto-testrun` | `false`, but a run is created whenever no run key is given | see above |
| `--qatouch-fail-on-red` | `qatouch-fail-on-red` | `false` | the pytest exit code is not changed by QA Touch |
| `--qatouch-comments` | `qatouch-comments` | `Status changed by pytest-qatouch plugin.` | the default comment |
| `--qatouch-identifier` | `qatouch-identifier` | `code` | cases addressed by code (`code`, `tr` or `key`) |
| `--qatouch-summary-file` | `qatouch-summary-file` | none | no file is written |
| `--qatouch-assign-to` | `qatouch-assign-to` | none | usage error when the plugin has to create a run |
| `--qatouch-milestone` | `qatouch-milestone` | none | usage error when the plugin has to create a run |

The command line wins over `pytest.ini`, and `--qatouch=false` turns the plugin
off even when the ini file turns it on.

If pushing fails (network, bad token, no matching case), the plugin prints why,
writes `"status": "error"` to the summary file, and sets the pytest exit code
to failure. Tests without a marker are ignored. If no test carries a marker,
nothing is pushed and the summary says `no-results`.

The plugin's own README has the filter language and the GitHub Action inputs.
