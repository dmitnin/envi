#!/bin/bash
#
# Install envi on a machine where it's developed: SSH keys, git identity, and a
# clone in ~/prj/envi that pushes over SSH.
#
#   curl -fsSL https://bitbucket.org/dmitnin/envi/raw/master/install_dev.sh | bash
#
# Runs install.sh in dev mode, so all install logic stays in one place.
# Arguments are passed on, e.g. an OS: ... | bash -s -- debian

main() {
    set -euo pipefail

    # ENVI_INSTALL_URL can point elsewhere, e.g. at a local file for testing.
    local install_url="${ENVI_INSTALL_URL:-https://bitbucket.org/dmitnin/envi/raw/master/install.sh}"

    curl -fsSL "$install_url" | ENVI_DEV=1 bash -s -- "$@"
}

main "$@"
