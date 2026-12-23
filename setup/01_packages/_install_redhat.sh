#!/bin/bash
#
# Install packages on Red Hat Enterprise Linux 9.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/utils.sh"


# RHEL 9's default python3 is 3.9; envi needs 3.12+, which AppStream ships as python3.12.
PACKAGES=(
    git
    openssh-clients
    python3.12
    python3.12-pip
    sqlite
    vim-enhanced
)

# Not in every RHEL 9 repository set (some need EPEL): a failure here is only a warning.
OPTIONAL_PACKAGES=(
    mc
    python3-pygments  # pygmentize
)

version_id="$(. /etc/os-release && echo "${VERSION_ID:-}")"
if [[ "${version_id%%.*}" != "9" ]]; then
    log_warning "This script targets RHEL 9, found VERSION_ID='$version_id'"
fi

# RHEL ships curl-minimal; installing the full curl package conflicts with it.
if ! command -v curl >/dev/null 2>&1; then
    PACKAGES+=(curl-minimal)
fi

log_info "Installing RHEL packages: ${PACKAGES[*]}"

as_root yum install -y "${PACKAGES[@]}"

log_info "Installing optional RHEL packages: ${OPTIONAL_PACKAGES[*]}"

for package in "${OPTIONAL_PACKAGES[@]}"; do
    as_root yum install -y "$package" \
        || log_warning "Failed to install '$package' (may need EPEL), skipped"
done

log_info "RHEL packages installed"
