# Contributing

## Set up

```shell
git clone https://github.com/MohamedRaslan/pytest-qatouch
cd pytest-qatouch
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pip install build twine flake8 mkdocs-material
```

Python 3.11 or newer, the same floor the package declares. The plugin reaches
QA Touch through [pyqatouch](https://github.com/MohamedRaslan/pyqatouch), so an
editable install of that repository is often what you want while you work on
both.

## Run what CI runs

```shell
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
pytest -q
python -m build
twine check dist/*
mkdocs build --strict
```

CI runs the first two on Python 3.11, 3.12 and 3.13, plus the metadata and
shellcheck checks on `action.yml` and the docs build. The release workflow is
what refuses an sdist that carries the tests.

## Tests never touch QA Touch

The suite drives the plugin against a fake API. Nothing in it needs a subdomain,
a token or a network, and a test that would write to a real instance does not
belong here. If you add a behaviour, add the test that fails without it.

## Propose a change

1. Open an issue for anything larger than a fix, so the shape can be agreed
   before the code exists.
2. One pull request per change, with a test, and a line in `CHANGELOG.md` under
   the unreleased version.
3. If you add an option, add it in three places: the parser, the `pytest.ini`
   key, and the table in `docs/configuration.md`. An option that exists in only
   two of them is a bug report waiting to happen.
4. Fill in the pull request template: what changed, why, and what proves it.

## The version and the release

The version lives in one place, `PACKAGE_VERSION` in `setup.py`. It is not read
from the commit history, so bump it by hand in the pull request that releases:
`1.0.0` for a break, `1.1.0` for new behaviour, `1.0.1` for a fix.

Releases are cut by dispatching `.github/workflows/release.yml` on `main`,
typing `PUBLISH`, and approving the run. The workflow tests, refuses a version
that is already on PyPI, uploads over OIDC trusted publishing, and only then
tags `v<version>`, moves `v<major>` (that moving tag is what
`uses: MohamedRaslan/pytest-qatouch@v1` points at) and creates the GitHub
Release, whose body is that version's section of `CHANGELOG.md` and whose assets
are the wheel and the sdist. Nothing is published by a push.

## What ships

The wheel and the sdist carry the plugin and nothing else: `MANIFEST.in` prunes
`tests`, and the release workflow fails if a tests path reappears in an
artifact. `doc/images/` is in the sdist because the README uses it.
