#!/bin/bash
#
# Manages this install of envi.
#
#     envi update [OS]   Pull the latest envi and run all setup steps, as install.sh does.
#                        OS overrides OS detection: debian, xubuntu, redhat or termux.
#     envi reload        Reload static/bashrc.sh, envi's aliases and settings, in the current shell.
#     envi --version     Print the date and time of the last commit, its hash, and whether
#                        there are local changes.
#     envi -h|--help
#
# The setup steps run even when there's nothing new to pull, which heals a broken setup. When the
# pull fails, nothing else runs. After an update, the current shell gets the new aliases and settings;
# other open shells don't.

# In bash, not Python: it has to work when the venv is broken.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
source "$SCRIPT_DIR/lib/log.sh"
source "$SCRIPT_DIR/lib/git.sh"


print_version() {
    local modified=""

    if ! git -C "$REPO_DIR" diff --quiet HEAD --; then
        modified=", modified"
    fi

    # The commit's own time zone, so that the same commit reads the same on every machine.
    echo "envi $(git -C "$REPO_DIR" log -1 --date=iso --format='%cd (%h)')$modified"
}

update() {
    local old_commit new_commit

    old_commit="$(git -C "$REPO_DIR" rev-parse HEAD)"
    log_info "Updating '$REPO_DIR'..."
    git -C "$REPO_DIR" pull --quiet --ff-only < /dev/null \
        || log_error_and_exit "Couldn't update '$REPO_DIR', see git's message above"
    new_commit="$(git -C "$REPO_DIR" rev-parse HEAD)"

    if [[ "$old_commit" == "$new_commit" ]]; then
        log_info "Nothing new to pull"
    else
        log_info "New commits:"
        git -C "$REPO_DIR" --no-pager log --reverse --date=short --format='  %cd %h %s' \
            "$old_commit..$new_commit" >&2
    fi

    "$REPO_DIR/setup/run_all.sh" "$@"
    print_version
}

main() {
    case "${1:-}" in
        update)
            shift
            if [[ $# -gt 1 || "${1:-}" == -* ]]; then
                log_error_and_exit "Usage: envi update [OS]"
            fi
            update "$@"
            ;;
        reload)
            # The function envi in static/bashrc.sh handles it: a script can't change its caller's shell.
            log_error_and_exit "Usage: envi reload, without arguments and in a shell that has sourced static/bashrc.sh"
            ;;
        --version)
            print_version
            ;;
        -h|--help)
            print_script_help "$0"
            ;;
        "")
            print_script_help "$0" >&2
            exit 1
            ;;
        *)
            log_error_and_exit "Unexpected argument: $1. See envi --help"
            ;;
    esac
}

# With exit on the same line, bash reads nothing more from this file, which the pull may have changed.
main "$@"; exit
