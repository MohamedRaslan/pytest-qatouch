# Configuration

Every option exists twice: as a command line flag and as a `pytest.ini` key. The
command line wins, and `--qatouch=false` turns the plugin off even when the ini
file turns it on.

## The connection

| command line | pytest.ini | default | when it is missing |
| --- | --- | --- | --- |
| `--qatouch` | `qatouch` | `false` | the plugin does nothing |
| `--qatouch-subdomain` | `qatouch-subdomain` | none | usage error when the plugin is on |
| `--qatouch-api-token` | `qatouch-api-token` | none | usage error when the plugin is on |
| `--qatouch-project-key` | `qatouch-project-key` | none | usage error when the plugin is on |

`QATOUCH_DOMAIN` and `QATOUCH_API_TOKEN` fill in the subdomain and the token
when the option is empty, so a CI job can export the secrets instead of putting
the token on a command line. An explicit option always wins over the
environment. `QATOUCH_BASE_URL` and `QATOUCH_RATE_LIMIT` are read by pyqatouch
as usual.

## The run

| command line | pytest.ini | default | what it does |
| --- | --- | --- | --- |
| `--qatouch-testrun-key` | `qatouch-testrun-key` | none | report into this run instead of creating one |
| `--qatouch-testrun-name` | `qatouch-testrun-name` | `pytest run {date} {time}` | title for the run the plugin creates |
| `--qatouch-filter` | `qatouch-filter` | `mode=automation` | which cases the created run holds |
| `--qatouch-auto-testrun` | `qatouch-auto-testrun` | on | create the run when no run key is given; `--qatouch-auto-testrun=false` turns that off |
| `--qatouch-assign-to` | `qatouch-assign-to` | none | user key for the created run |
| `--qatouch-milestone` | `qatouch-milestone` | none | milestone key for the created run |

A run the plugin creates needs an assignee and a milestone: QA Touch rejects a
run with neither, so those two are required unless you pass
`--qatouch-testrun-key` and report into a run that already exists.

## The results

| command line | pytest.ini | default | what it does |
| --- | --- | --- | --- |
| `--qatouch-fail-on-red` | `qatouch-fail-on-red` | `false` | exit non-zero when the run is not green |
| `--qatouch-comments` | `qatouch-comments` | `Status changed by pytest-qatouch plugin.` | comment stored with every result |
| `--qatouch-identifier` | `qatouch-identifier` | `code` | how cases are addressed: `code`, `tr` or `key` |
| `--qatouch-summary-file` | `qatouch-summary-file` | none | write the run key, pass rate and counts as JSON |

## The marker

```python
@pytest.mark.qatouch(TR=12)
```

`TR=` is the keyword, whatever `--qatouch-identifier` says; the identifier
option picks how the number is addressed on the API, not how it is written in
the test. `TR(12)`, `TR("12")` and `TR("TR0012")` all mean the same case.
Parameterised tests take a marker per parameter:

```python
@pytest.mark.parametrize("n", [pytest.param(1, marks=TR(11)), pytest.param(2, marks=TR(12))])
def test_cases(n):
    assert n
```

## What happens when something is wrong

If pushing fails (network, bad token, no matching case), the plugin prints why,
writes `"status": "error"` to the summary file, and sets the pytest exit code to
failure. Tests without a marker are ignored; if no test carries one, nothing is
pushed and the summary says `no-results`.
