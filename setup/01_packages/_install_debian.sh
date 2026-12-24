#!/bin/bash
#
# Install command-line packages on Debian (also the base for Xubuntu).

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/utils.sh"


PACKAGES=(
    curl
    git
    mc
    openssh-client
    python-is-python3
    python3-pygments  # pygmentize
    python3-venv
    sqlite3
    vim
)

# Only what's missing, so that sudo asks for a password only when there's something to install.
mapfile -t missing < <(missing_dpkg_packages "${PACKAGES[@]}")
if [[ ${#missing[@]} -eq 0 ]]; then
    log_info_dim "Debian packages already installed: ${PACKAGES[*]}"
    exit 0
fi

log_info "Installing Debian packages: ${missing[*]}"

as_root apt-get update
as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y "${missing[@]}"

log_info "Debian packages installed"
