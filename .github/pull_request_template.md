## What changed

## Why

## What proves it

- [ ] `pytest -q`
- [ ] `flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics`
- [ ] `python -m build` and `twine check dist/*` (if packaging changed)
- [ ] `mkdocs build --strict` (if a page changed)
- [ ] a test that fails without this change

If you added or changed an option: is it in the parser, the `pytest.ini` key and
the table in `docs/configuration.md`? If you changed the action: did the action
check still run?

If this releases, `PACKAGE_VERSION` in `setup.py` and `CHANGELOG.md` move in the
same pull request.
