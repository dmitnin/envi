#!/bin/bash
#
# Set up the sqlite3 shell: link ~/.sqliterc to envi's static/sqliterc.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$REPO_DIR/lib/bash/utils.sh"


link_file "$REPO_DIR/static/sqliterc" "$HOME/.sqliterc"
