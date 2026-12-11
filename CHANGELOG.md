# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0]

The plugin now creates the test run itself, and it reaches QA Touch through
[pyqatouch](https://github.com/MohamedRaslan/pyqatouch) instead of keeping its
own copy of the API.

### Changed

- The client is `pyqatouch`, so the plugin inherits its pagination, its retries,
  its rate limiter and its status resolution. The dependency is
  `pyqatouch>=0.2`.
- Python 3.11 or newer.
- The sdist no longer ships the tests; `MANIFEST.in` prunes them and the release
  workflow fails if a tests path comes back.

### Added

- **The run is created for you.** `--qatouch-testrun-key` is no longer required:
  the plugin creates the run from a case filter (`--qatouch-filter`, default
  `mode=automation`), names it (`--qatouch-testrun-name`), and fills in the
  assignee and milestone the API demands (`--qatouch-assign-to`,
  `--qatouch-milestone`). Passing a run key still reports into an existing run.
- `--qatouch-fail-on-red`, so a green pytest cannot hide a red QA Touch run.
- `--qatouch-summary-file`, which writes the run key, the pass rate and the
  counts as JSON for a later job to read.
- `--qatouch-identifier` and `--qatouch-comments`, to choose how a case number is
  addressed and what comment is stored with each result.
- A reusable GitHub Action: one `uses: MohamedRaslan/pytest-qatouch@v1` line
  installs the plugin, runs the suite, creates the run and pushes the results.
  `v1` is a moving tag that follows the 1.x line.
- Its own documentation site, at
  https://mohamedraslan.github.io/pytest-qatouch/.

Before 1.0.0 the plugin took `--qatouch`, `--qatouch-subdomain`,
`--qatouch-api-token`, `--qatouch-project-key` and `--qatouch-testrun-key`, and
required a run that already existed. All five still work.
