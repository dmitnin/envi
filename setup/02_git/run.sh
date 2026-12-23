#!/bin/bash
#
# Configure git. On a dev install also set the git identity and create SSH keys
# for Bitbucket and GitHub.
#
# A clone is a dev install unless it has `envi.dev = false` in its git config,
# as install.sh sets for read-only installs. A clone made by hand is a dev install.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$REPO_DIR/bash/lib/log.sh"


"$SCRIPT_DIR/_configure_git.sh"

if [[ "$(git -C "$REPO_DIR" config --bool --get envi.dev || true)" == "false" ]]; then
    log_info_dim "Read-only install: git identity and SSH keys skipped"
else
    "$SCRIPT_DIR/_set_identity.sh"
    "$SCRIPT_DIR/_setup_ssh.sh"
fi
