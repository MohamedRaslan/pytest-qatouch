#!/usr/bin/env bash
# Run pytest with the plugin, then write the action's outputs.
#
# No `set -e`: a red suite is exactly the run we want to report, and the
# outputs still have to be written before the step exits with pytest's status.
set -uo pipefail

working_directory="${INPUT_WORKING_DIRECTORY:-.}"
cd "$working_directory" || exit 2

summary="${RUNNER_TEMP:-${TMPDIR:-/tmp}}/qatouch-summary.json"
rm -f "$summary"

arguments=(
  --qatouch true
  --qatouch-subdomain "${INPUT_DOMAIN:?domain is required}"
  --qatouch-api-token "${INPUT_API_TOKEN:?api-token is required}"
  --qatouch-project-key "${INPUT_PROJECT_KEY:?project-key is required}"
  --qatouch-summary-file "$summary"
)

[ -n "${INPUT_TESTRUN_KEY:-}" ] && arguments+=(--qatouch-testrun-key "$INPUT_TESTRUN_KEY")
[ -n "${INPUT_RUN_NAME:-}" ] && arguments+=(--qatouch-testrun-name "$INPUT_RUN_NAME")
[ -n "${INPUT_FILTER:-}" ] && arguments+=(--qatouch-filter "$INPUT_FILTER")
[ -n "${INPUT_ASSIGN_TO:-}" ] && arguments+=(--qatouch-assign-to "$INPUT_ASSIGN_TO")
[ -n "${INPUT_MILESTONE:-}" ] && arguments+=(--qatouch-milestone "$INPUT_MILESTONE")
[ -n "${INPUT_IDENTIFIER:-}" ] && arguments+=(--qatouch-identifier "$INPUT_IDENTIFIER")
[ -n "${INPUT_COMMENTS:-}" ] && arguments+=(--qatouch-comments "$INPUT_COMMENTS")
case "${INPUT_FAIL_ON_RED:-false}" in
  true | True | TRUE | 1 | yes | on) arguments+=(--qatouch-fail-on-red true) ;;
esac

# shellcheck disable=SC2086  # the input is a list of pytest arguments
python -m pytest "${arguments[@]}" ${INPUT_ARGS:-}
status=$?

python "$GITHUB_ACTION_PATH/scripts/write_outputs.py" "$summary"

exit "$status"
