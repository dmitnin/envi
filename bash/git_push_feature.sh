#!/bin/bash
#
# Pushes the current branch to origin, and sets it as the upstream, if it is one of your feature
# branches: its name matches one of the colon-separated globs in ENVI_GIT_FEATURE_BRANCHES, e.g.
# 'feature/<name>/*:release/*', which must be set.
#
# --any  Push any branch: skip the check, and don't require ENVI_GIT_FEATURE_BRANCHES.
#
# Other arguments go to git push, e.g. --force-with-lease, and so do all arguments after --.
#
#     git-push-feature [--any] [GIT PUSH OPTION]... [-- GIT PUSH OPTION...]
#     git-push-feature -h|--help

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/lib/log.sh"
source "$SCRIPT_DIR/lib/git.sh"


any_branch=false
git_push_args=()
while [[ $# -gt 0 ]]; do
    case $1 in
        --any)
            any_branch=true
            ;;
        -h|--help)
            print_script_help "$0"
            exit 0
            ;;
        --)
            shift
            git_push_args+=("$@")
            break
            ;;
        *)
            git_push_args+=("$1")
            ;;
    esac
    shift
done

branch="$(git_current_branch)"
if [[ $any_branch == true ]]; then
    log_warning "--any: '$branch' is not checked against ENVI_GIT_FEATURE_BRANCHES"
else
    git_require_feature_branch "$branch"
fi

log_info "Pushing '$branch' to origin..."
git push --set-upstream "${git_push_args[@]}" origin "$branch"
