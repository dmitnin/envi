#!/bin/bash
#
# Merges the latest main branch into the current feature branch: switches to the main branch, pulls
# it, switches back and merges it. Refuses to start unless the current branch is one of your feature
# branches (its name matches one of the colon-separated globs in ENVI_GIT_FEATURE_BRANCHES, e.g.
# 'feature/<name>/*:release/*', which must be set) and tracked files have no staged or unstaged changes.
#
# The main branch is the one origin/HEAD names, master if origin/HEAD is not set. The pull only
# fast-forwards: local commits on the main branch stop it.
#
# --any  Merge into any branch but the main branch itself: skip the check, and don't require
#        ENVI_GIT_FEATURE_BRANCHES.
#
#     git-merge-master [--any]
#     git-merge-master -h|--help

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib/log.sh"
source "$SCRIPT_DIR/lib/git.sh"


any_branch=false
while [[ $# -gt 0 ]]; do
    case $1 in
        --any)
            any_branch=true
            ;;
        -h|--help)
            print_script_help "$0"
            exit 0
            ;;
        *)
            log_error_and_exit "Unexpected argument: $1"
            ;;
    esac
    shift
done

branch="$(git_current_branch)"
main_branch="$(git_main_branch)"

if [[ "$branch" == "$main_branch" ]]; then
    log_error_and_exit "Already on the main branch '$main_branch'."
elif [[ $any_branch == true ]]; then
    log_warning "--any: '$branch' is not checked against ENVI_GIT_FEATURE_BRANCHES"
else
    git_require_feature_branch "$branch"
fi

git_require_clean_work_tree

# Whatever fails from here on, end up back on the feature branch
return_to_branch() {
    if [[ "$(git symbolic-ref --quiet --short HEAD || true)" != "$branch" ]]; then
        log_warning "Switching back to '$branch'"
        git checkout --quiet "$branch"
    fi
}
trap return_to_branch EXIT

log_info "Updating '$main_branch'..."
git checkout --quiet "$main_branch"
git pull --ff-only

git checkout --quiet "$branch"

log_info "Merging '$main_branch' into '$branch'..."
git merge "$main_branch"
