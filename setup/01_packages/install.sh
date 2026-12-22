#!/bin/bash
#
# Install system packages for the current OS.
#
# Usage: install.sh [debian|xubuntu|redhat|termux]
#
# Without an argument the OS is detected. Pass one to override detection,
# e.g. `debian` on a plain Ubuntu server where the desktop extras aren't wanted.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/bash/log.sh"


detect_os() {
    # Termux: check pkg too, since proot-distro guests may inherit $PREFIX.
    if [[ "${PREFIX:-}" == */com.termux/* ]] && command -v pkg >/dev/null 2>&1; then
        echo "termux"
        return
    fi

    if [[ ! -r /etc/os-release ]]; then
        echo "unknown"
        return
    fi

    local id
    id="$(. /etc/os-release && echo "${ID:-}")"

    case "$id" in
        debian) echo "debian" ;;
        ubuntu) echo "xubuntu" ;;
        rhel)   echo "redhat" ;;
        *)      echo "unknown ($id)" ;;
    esac
}

main() {
    local os="${1:-}"

    if [[ -z "$os" ]]; then
        os="$(detect_os)"
        log_info "Detected OS: $os"
    fi

    case "$os" in
        debian|xubuntu|redhat|termux)
            "$SCRIPT_DIR/install_$os.sh"
            ;;
        *)
            log_error_and_exit "Unsupported OS: $os. Pass one of: debian, xubuntu, redhat, termux"
            ;;
    esac
}

main "$@"
