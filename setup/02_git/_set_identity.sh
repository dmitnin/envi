#!/bin/bash
#
# Set the git identity globally: the user's name and email.
#
# Each is kept if already set. Otherwise it's taken from the ENVI_GIT_USER_NAME
# and ENVI_GIT_USER_EMAIL environment variables, or asked for.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/log.sh"


# Read from the terminal, since stdin may be the script itself (curl | bash).
prompt_value() {
    local prompt="$1"
    local value=""

    echo -n "$prompt" >&2
    read -r value 2>/dev/null < /dev/tty || true
    echo "$value"
}

set_identity() {
    local key="$1"
    local env_name="$2"
    local prompt="$3"
    local value

    value="$(git config --global --get "$key" || true)"
    if [[ -n "$value" ]]; then
        log_info_dim "Git $key is already set: '$value'"
        return 0
    fi

    value="${!env_name:-}"
    if [[ -z "$value" ]]; then
        value="$(prompt_value "$prompt")"
    fi
    if [[ -z "$value" ]]; then
        log_error_and_exit "Git $key is not set: pass it in $env_name or type it when asked"
    fi

    git config --global "$key" "$value"
    log_info "Git $key set: '$value'"
}


set_identity user.name  ENVI_GIT_USER_NAME  "Git user name: "
set_identity user.email ENVI_GIT_USER_EMAIL "Git user email: "
