#!/bin/bash
#
# Install command-line packages on Debian (also the base for Xubuntu).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/bash/utils.sh"


PACKAGES=(
    curl
    git
    mc
    openssh-client
    python-is-python3
    python3-coverage
    python3-pygments  # pygmentize
    python3-venv
    sqlite3
    vim
)

log_info "Installing Debian packages: ${PACKAGES[*]}"

as_root apt-get update
as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y "${PACKAGES[@]}"

log_info "Debian packages installed"
