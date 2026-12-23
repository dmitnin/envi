#!/bin/bash
#
# Run envi's Python tests in python/test with envi's venv.
#
# Usage: run_tests.sh [--coverage] [UNITTEST_ARGS...]
#
# With --coverage, also write an HTML coverage report to htmlcov/ in the
# repository root. Other arguments go to `python -m unittest discover`.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
source "$REPO_DIR/bash/lib/log.sh"


VENV_PYTHON="$HOME/.envi/venv/bin/python"
PYTHON_DIR="$SCRIPT_DIR"
COVERAGE_DIR="$REPO_DIR/htmlcov"


main() {
    local coverage=0

    if [[ "${1:-}" == "--coverage" ]]; then
        coverage=1
        shift
    fi

    if [[ ! -x "$VENV_PYTHON" ]]; then
        log_error_and_exit "No venv '$VENV_PYTHON': run setup/06_venv/run.sh first"
    fi

    # Tests import both executables in python/ and modules in python/src.
    cd "$PYTHON_DIR"
    export PYTHONPATH="$PYTHON_DIR:$PYTHON_DIR/src${PYTHONPATH:+:$PYTHONPATH}"
    local discover=(-m unittest discover --start-directory test "$@")

    if (( coverage )); then
        "$VENV_PYTHON" -m coverage run --data-file="$REPO_DIR/.coverage" \
            --source="$PYTHON_DIR" --omit='test/*' "${discover[@]}"
        "$VENV_PYTHON" -m coverage html --data-file="$REPO_DIR/.coverage" -d "$COVERAGE_DIR"
        log_info "Coverage report: '$COVERAGE_DIR/index.html'"
    else
        "$VENV_PYTHON" "${discover[@]}"
    fi
}

main "$@"
