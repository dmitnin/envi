#!/bin/bash
#
# Install packages on Xubuntu: the Debian command-line set, plus Xubuntu-only
# packages if any are needed later.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/log.sh"


"$SCRIPT_DIR/_install_debian.sh"

log_info "Xubuntu packages installed"
