#!/bin/bash
#
# Install packages in Termux (Android). No root: pkg installs into $PREFIX.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/bash/log.sh"


# Termux's python is current (3.12+) and includes venv and pip.
# Coverage and pygments aren't packaged here; they come from pip in the venv step.
PACKAGES=(
    curl
    git
    mc
    openssh
    python
    sqlite
    vim
)

log_info "Installing Termux packages: ${PACKAGES[*]}"

pkg install -y "${PACKAGES[@]}"

log_info "Termux packages installed"
