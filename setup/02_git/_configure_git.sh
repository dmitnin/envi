#!/bin/bash
#
# Configure git globally: editor and diff-highlight pager.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/log.sh"


# Where git packages put the diff-highlight script.
DIFF_HIGHLIGHT_CANDIDATES=(
    /usr/share/doc/git/contrib/diff-highlight/diff-highlight  # Debian, Ubuntu
    /usr/share/git-core/contrib/diff-highlight                # RHEL
    "${PREFIX:-/usr}/share/git-core/contrib/diff-highlight"   # Termux
    "${PREFIX:-/usr}/share/doc/git/contrib/diff-highlight/diff-highlight"
)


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


git config --global core.editor vim
log_info "Git editor set: 'vim'"

# Highlight the changed part of each line in `git diff`, `git log -p`,
# `git show` and `git add -p`.
set_diff_highlight
