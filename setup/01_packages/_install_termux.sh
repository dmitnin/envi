#!/bin/bash
#
# Install packages in Termux (Android). No root: pkg installs into $PREFIX.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/utils.sh"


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

# Only what's missing: pkg would update its package lists from the mirrors every time.
mapfile -t missing < <(missing_dpkg_packages "${PACKAGES[@]}")
if [[ ${#missing[@]} -eq 0 ]]; then
    log_info_dim "Termux packages already installed: ${PACKAGES[*]}"
    exit 0
fi

log_info "Installing Termux packages: ${missing[*]}"

pkg install -y "${missing[@]}"

log_info "Termux packages installed"
