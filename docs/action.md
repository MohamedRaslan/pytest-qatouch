# The GitHub Action

This is the optional convenience. The plugin already works in any CI with
`pip install pytest-qatouch` and `pytest --qatouch=true`, and that is the path
the [home page](index.md) recommends.

The repository is also a composite action. It runs the same pytest with the same
options, and what it adds is: a job summary table, `run_key`, `pass_rate` and
`status` as outputs, and one place to pass values instead of remembering flag
names. It does nothing the plugin cannot do with flags.

```yaml
      - uses: MohamedRaslan/pytest-qatouch@v1
        with:
          domain: ${{ secrets.QATOUCH_DOMAIN }}
          api-token: ${{ secrets.QATOUCH_API_TOKEN }}
          project-key: ${{ vars.QATOUCH_PROJECT }}
          run-name: "CI ${{ github.ref_name }} #${{ github.run_number }}"
          filter: mode=automation
          assign-to: ${{ vars.QATOUCH_ASSIGN_TO }}
          milestone: ${{ vars.QATOUCH_MILESTONE }}
```

`v1` is the moving tag for the 1.x line.

## Inputs

| input | required | default | what it does |
| --- | --- | --- | --- |
| `domain` | yes | | your QA Touch subdomain |
| `api-token` | yes | | the api-token, from a repository secret |
| `project-key` | yes | | the project the run belongs to |
| `testrun-key` | no | | report into this run instead of creating one |
| `run-name` | no | `GitHub Actions {date} {time}` | title for the created run |
| `filter` | no | `mode=automation` | which cases the created run holds |
| `assign-to` | no | | user key for the created run, required when the action creates one |
| `milestone` | no | | milestone key for the created run, required when it creates one |
| `identifier` | no | `code` | `code`, `tr` or `key` |
| `comments` | no | `Status changed by pytest-qatouch plugin.` | comment stored with every result |
| `fail-on-red` | no | `false` | fail the step when the run is not green |
| `args` | no | | extra pytest arguments, e.g. `-m smoke tests/` |
| `working-directory` | no | `.` | where to run pytest |
| `python-version` | no | | Python to run pytest with |
| `requirements` | no | | anything to install first, e.g. `-r requirements.txt` |
| `pyqatouch-version` | no | | pyqatouch version to install; empty takes the latest release |
| `pytest-qatouch-version` | no | | plugin version to install; empty installs this action's own copy |

## Outputs

| output | what it is |
| --- | --- |
| `run_key` | the QA Touch run the results went into |
| `pass_rate` | the run's pass rate, as QA Touch reports it |
| `status` | `pushed`, `no-results` or `error` |
| `summary` | path to the JSON summary the plugin wrote |

## Running it locally

```shell
pip install pyqatouch pytest-qatouch
export QATOUCH_DOMAIN=acme
export QATOUCH_API_TOKEN=...
pytest --qatouch=true --qatouch-project-key=ACME --qatouch-testrun-key=vw8Ml
```

Nothing here needs the action; the action is the same two commands in a
workflow.
