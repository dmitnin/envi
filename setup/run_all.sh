#!/bin/bash
#
# Run every setup step, setup/NN_*/run.sh, in the order of their numbers.
#
# Usage: run_all.sh [OS]
#
# OS is passed to setup/01_packages/run.sh to override OS detection.
# Every step is safe to run again, so re-running this heals the whole setup.
# Stops at the first step that fails.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../bash/lib/log.sh"


main() {
    local os="${1:-}"
    local step_script step_name

    # The glob expands in sorted order, which the two-digit numbers rely on.
    for step_script in "$SCRIPT_DIR"/[0-9][0-9]_*/run.sh; do
        step_name="$(basename "$(dirname "$step_script")")"

        echo >&2
        log_info "${BOLD}==== Step $step_name ====${RESET}"

        if [[ "$step_name" == *_packages ]]; then
            "$step_script" ${os:+"$os"} || log_error_and_exit "Step '$step_name' failed"
        else
            "$step_script" || log_error_and_exit "Step '$step_name' failed"
        fi
    done

    echo >&2
    log_info "All setup steps done. Shells that are already open need a reload to use them"
}

main "$@"
