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

# Only what's missing, so that sudo asks for a password only when there's something to install.
mapfile -t missing < <(missing_rpm_packages "${PACKAGES[@]}")
# An optional package missing from the repositories would be retried, with sudo, on every run.
missing_optional=()
for package in $(missing_rpm_packages "${OPTIONAL_PACKAGES[@]}"); do
    if yum -q list --available "$package" >/dev/null 2>&1; then
        missing_optional+=("$package")
    else
        log_info_dim "Optional package '$package' isn't available (may need EPEL), skipped"
    fi
done

if [[ ${#missing[@]} -eq 0 && ${#missing_optional[@]} -eq 0 ]]; then
    log_info_dim "RHEL packages: nothing to install"
    exit 0
fi

if [[ ${#missing[@]} -gt 0 ]]; then
    log_info "Installing RHEL packages: ${missing[*]}"
    as_root yum install -y "${missing[@]}"
fi

if [[ ${#missing_optional[@]} -gt 0 ]]; then
    log_info "Installing optional RHEL packages: ${missing_optional[*]}"
    for package in "${missing_optional[@]}"; do
        as_root yum install -y "$package" \
            || log_warning "Failed to install '$package' (may need EPEL), skipped"
    done
fi

log_info "RHEL packages installed"
