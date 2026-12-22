#!/bin/bash
#
# Make ~/.bashrc source envi's static/bashrc.sh.
#
# Appends one line, once. The line checks that the file exists, so a moved or
# deleted envi doesn't break shell start.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$REPO_DIR/lib/bash/log.sh"


BASHRC="$HOME/.bashrc"
ENVI_BASHRC="$REPO_DIR/static/bashrc.sh"
SOURCE_LINE="[ -f \"$ENVI_BASHRC\" ] && source \"$ENVI_BASHRC\""


touch "$BASHRC"

if grep -Fxq "$SOURCE_LINE" "$BASHRC"; then
    log_info_dim "File '$BASHRC' already sources '$ENVI_BASHRC'"
    exit 0
fi

# Separate from the existing content by a blank line.
if [[ -s "$BASHRC" ]]; then
    if [[ "$(tail -c1 "$BASHRC")" != "" ]]; then
        echo >> "$BASHRC"
    fi
    echo >> "$BASHRC"
fi

echo "$SOURCE_LINE" >> "$BASHRC"

log_info "File '$BASHRC' now sources '$ENVI_BASHRC'. Open a new shell to use it"
