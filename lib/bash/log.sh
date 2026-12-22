# Logging helpers; all output goes to stderr. Source this file, don't run it.

source "$(dirname "${BASH_SOURCE[0]}")/colors.sh"


log_error_and_exit() {
    echo -e "${RED}${BOLD}[ERROR] ${RESET}${RED}$1${RESET}" >&2
    exit 1
}

log_warning() {
    echo -e "${YELLOW}${BOLD}[WARNING] ${RESET}${YELLOW}$1${RESET}" >&2
}

log_info() {
    echo -e "${BOLD}[INFO] ${RESET}$1" >&2
}

log_info_dim() {
    echo -e "${BOLD}${GRAY}[INFO] ${RESET}${GRAY}$1${RESET}" >&2
}
