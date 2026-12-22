# General helpers. Source this file, don't run it.

source "$(dirname "${BASH_SOURCE[0]}")/log.sh"


# Run a command as root: directly if already root (containers, proot), else via sudo.
as_root() {
    if [[ $EUID -eq 0 ]]; then
        "$@"
    elif command -v sudo >/dev/null 2>&1; then
        sudo "$@"
    else
        log_error_and_exit "Root privileges are required to run '$*', but sudo is not installed"
    fi
}
