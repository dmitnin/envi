#!/bin/bash
#
# Configure git globally: editor, diff-highlight pager and, with --identity,
# the user's name and email.
#
# Usage: _configure_git.sh [--identity]
#
# The identity is kept if already set. Otherwise it's taken from the
# GIT_USER_NAME and GIT_USER_EMAIL environment variables, or asked for.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/bash/log.sh"


# Where git packages put the diff-highlight script.
DIFF_HIGHLIGHT_CANDIDATES=(
    /usr/share/doc/git/contrib/diff-highlight/diff-highlight  # Debian, Ubuntu
    /usr/share/git-core/contrib/diff-highlight                # RHEL
    "${PREFIX:-/usr}/share/git-core/contrib/diff-highlight"   # Termux
    "${PREFIX:-/usr}/share/doc/git/contrib/diff-highlight/diff-highlight"
)


# Read from the terminal, since stdin may be the script itself (curl | bash).
prompt_value() {
    local prompt="$1"
    local value=""

    echo -n "$prompt" >&2
    read -r value 2>/dev/null < /dev/tty || true
    echo "$value"
}

set_identity() {
    local key="$1"
    local env_name="$2"
    local prompt="$3"
    local value

    value="$(git config --global --get "$key" || true)"
    if [[ -n "$value" ]]; then
        log_info_dim "Git $key is already set: '$value'"
        return 0
    fi

    value="${!env_name:-}"
    if [[ -z "$value" ]]; then
        value="$(prompt_value "$prompt")"
    fi
    if [[ -z "$value" ]]; then
        log_error_and_exit "Git $key is not set: pass it in $env_name or type it when asked"
    fi

    git config --global "$key" "$value"
    log_info "Git $key set: '$value'"
}

set_diff_highlight() {
    local path

    for path in "${DIFF_HIGHLIGHT_CANDIDATES[@]}"; do
        if [[ -f "$path" ]]; then
            git config --global pager.diff "perl $path | less"
            git config --global pager.log  "perl $path | less"
            git config --global pager.show "perl $path | less"
            git config --global interactive.diffFilter "perl $path"
            log_info "Git pager set to diff-highlight '$path'"
            return 0
        fi
    done

    log_warning "diff-highlight not found, git pager unchanged"
}


if [[ "${1:-}" == "--identity" ]]; then
    set_identity user.name  GIT_USER_NAME  "Git user name: "
    set_identity user.email GIT_USER_EMAIL "Git user email: "
fi

git config --global core.editor vim
log_info "Git editor set: 'vim'"

# Highlight the changed part of each line in `git diff`, `git log -p`,
# `git show` and `git add -p`.
set_diff_highlight
