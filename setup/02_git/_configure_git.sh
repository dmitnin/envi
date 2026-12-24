#!/bin/bash
#
# Configure git globally: editor, diff-highlight pager, and the rewrite of old Bitbucket SSH URLs.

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

# Bitbucket moved SSH from bitbucket.org to ssh.bitbucket.org; the old host refuses SSH.
# Rewrite old URLs on the fly, so clones made before the move keep working unchanged.
git config --global url."git@ssh.bitbucket.org:".insteadOf "git@bitbucket.org:"
log_info "Git rewrites 'git@bitbucket.org:' URLs to 'git@ssh.bitbucket.org:'"
