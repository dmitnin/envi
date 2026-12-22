#!/bin/bash
#
# Configure git and create SSH keys for Bitbucket and GitHub.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"


"$SCRIPT_DIR/_configure_git.sh"
"$SCRIPT_DIR/_setup_ssh.sh"
