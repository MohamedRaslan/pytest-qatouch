# Security

## Supported versions

The 1.x line. The latest release on PyPI receives fixes.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private
reporting: **Security -> Report a vulnerability** on
[the repository](https://github.com/MohamedRaslan/pytest-qatouch/security/advisories/new).
It stays private between you and the maintainer until a fix is out.

Include what you did, what happened, and the version you were on. You will get an
answer within a week.

## What never goes in an issue

A QA Touch **api-token** and your instance **subdomain** are credentials: the
token is the whole of your access to that instance. A CI log often contains
both, because the action passes them as inputs. Before you paste a workflow
file, a `pytest.ini` or a run log into an issue, replace the subdomain with
`acme` and the token with `...`. If you have already pasted one, revoke it in
QA Touch under **User menu -> Edit profile -> Generate API Key** and report it
privately rather than editing the issue.

## What this plugin touches

- The QA Touch subdomain and api-token, from a command line flag, a `pytest.ini`
  key, or `QATOUCH_DOMAIN` and `QATOUCH_API_TOKEN` in the environment.
- The QA Touch API, through pyqatouch, over HTTPS.
- Nothing else: no telemetry, no home call, no files beyond the summary file you
  ask for with `--qatouch-summary-file`.
