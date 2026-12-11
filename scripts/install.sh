#!/usr/bin/env bash
# Install pytest, the QA Touch client and the plugin.
#
# Everything comes from the inputs the action maps into the environment, so the
# script can be run on its own:
#   INPUT_WORKING_DIRECTORY=. INPUT_REQUIREMENTS="-r requirements.txt" \
#   GITHUB_ACTION_PATH=$PWD bash scripts/install.sh
set -euo pipefail

working_directory="${INPUT_WORKING_DIRECTORY:-.}"
if [ ! -d "$working_directory" ]; then
  echo "::error::working-directory '$working_directory' does not exist"
  exit 1
fi
cd "$working_directory"

python -m pip install --upgrade pip
python -m pip install pytest

# The client: an exact version, then the latest release, then git.
if [ -n "${INPUT_PYQATOUCH_VERSION:-}" ]; then
  echo "Installing pyqatouch==${INPUT_PYQATOUCH_VERSION} from PyPI"
  python -m pip install "pyqatouch==${INPUT_PYQATOUCH_VERSION}"
elif python -m pip install pyqatouch >"${RUNNER_TEMP:-/tmp}/pyqatouch-pypi.log" 2>&1; then
  echo "Installed pyqatouch from PyPI"
else
  ref="${INPUT_PYQATOUCH_REF:-main}"
  echo "pyqatouch is not on PyPI yet; installing it from git (${ref})"
  python -m pip install "pyqatouch @ git+https://github.com/MohamedRaslan/pyqatouch@${ref}"
fi

# The plugin: an exact version, or the one this action ships.
if [ -n "${INPUT_PYTEST_QATOUCH_VERSION:-}" ]; then
  python -m pip install "pytest-qatouch==${INPUT_PYTEST_QATOUCH_VERSION}"
else
  python -m pip install --no-deps "$GITHUB_ACTION_PATH"
fi

if [ -n "${INPUT_REQUIREMENTS:-}" ]; then
  echo "Installing the project requirements: ${INPUT_REQUIREMENTS}"
  # shellcheck disable=SC2086  # the input is a list of pip arguments
  python -m pip install ${INPUT_REQUIREMENTS}
fi

python - <<'PY'
import pyqatouch
import pytest_qatouch

print(f"pyqatouch {pyqatouch.__version__} / pytest-qatouch {pytest_qatouch.__version__}")
PY
