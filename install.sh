#!/bin/bash
#
# Install envi read-only: no SSH keys, no git identity, pushing disabled.
#
#   curl -fsSL https://dmitnin.github.io/envi/install.sh | bash
#
# For a machine where envi is developed, use install_dev.sh instead, which runs
# this script with ENVI_DEV=1.
#
# Pass an OS to override detection (debian, xubuntu, redhat, termux):
#
#   curl -fsSL https://dmitnin.github.io/envi/install.sh | bash -s -- debian
#
# Clones envi over HTTPS into $ENVI_DIR, by default ~/.envi/src (read-only)
# or ~/prj/envi (dev), then runs all setup steps. Running it again updates the
# clone and re-runs them.
#
# Everything is inside main(), so a download cut off halfway runs nothing.

main() {
    set -euo pipefail

    local dev="${ENVI_DEV:-0}"
    local envi_dir
    # ENVI_REPO_URL can point elsewhere, e.g. at a local repository for testing.
    local repo_url="${ENVI_REPO_URL:-https://github.com/dmitnin/envi.git}"
    local push_url="git@github.com:dmitnin/envi.git"

    if [[ "$dev" == "1" ]]; then
        envi_dir="${ENVI_DIR:-$HOME/prj/envi}"
    else
        envi_dir="${ENVI_DIR:-$HOME/.envi/src}"
    fi

    # Nothing from the repository exists yet: minimal helpers of our own.

    log_info() {
        echo -e "\e[1m[INFO] \e[0m$1" >&2
    }

    log_error_and_exit() {
        echo -e "\e[38;2;255;40;40m\e[1m[ERROR] \e[0m\e[38;2;255;40;40m$1\e[0m" >&2
        exit 1
    }

    as_root() {
        if [[ $EUID -eq 0 ]]; then
            "$@"
        elif command -v sudo >/dev/null 2>&1; then
            sudo "$@"
        else
            log_error_and_exit "Root privileges are required to run '$*', but sudo is not installed"
        fi
    }

    # Just enough to clone; setup/01_packages installs the rest.
    if ! command -v git >/dev/null 2>&1; then
        log_info "Installing git..."
        if [[ "${PREFIX:-}" == */com.termux/* ]] && command -v pkg >/dev/null 2>&1; then
            pkg install -y git
        elif command -v apt-get >/dev/null 2>&1; then
            as_root apt-get update
            as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y git
        elif command -v yum >/dev/null 2>&1; then
            as_root yum install -y git
        else
            log_error_and_exit "Can't install git: no pkg, apt-get or yum. Install git and run again"
        fi
    fi

    if [[ -d "$envi_dir/.git" ]]; then
        # A clone made before envi moved to GitHub still fetches from Bitbucket
        if [[ "$(git -C "$envi_dir" remote get-url origin 2>/dev/null || true)" != "$repo_url" ]]; then
            log_info "Fetching '$envi_dir' from '$repo_url' from now on"
            git -C "$envi_dir" remote set-url origin "$repo_url"
        fi

        log_info "Updating '$envi_dir'..."
        git -C "$envi_dir" pull --ff-only < /dev/null \
            || log_info "Couldn't update '$envi_dir' (local changes?), using it as it is"
    elif [[ -e "$envi_dir" ]]; then
        log_error_and_exit "'$envi_dir' exists but isn't a git repository. Move it away or set ENVI_DIR"
    else
        log_info "Cloning '$repo_url' to '$envi_dir'..."
        mkdir -p "$(dirname "$envi_dir")"
        git clone -q "$repo_url" "$envi_dir" < /dev/null
    fi

    # The mode is kept in the clone, so re-running setup/run_all.sh keeps it.
    if [[ "$dev" == "1" ]]; then
        git -C "$envi_dir" config envi.dev true
        # Fetch over HTTPS, push over SSH once setup/02_git has made the keys.
        git -C "$envi_dir" remote set-url --push origin "$push_url"
        log_info "Dev install in '$envi_dir': pushes to '$push_url'"
    else
        git -C "$envi_dir" config envi.dev false
        # Not a URL: makes any push fail at once.
        git -C "$envi_dir" remote set-url --push origin "PUSH_DISABLED"
        log_info "Read-only install in '$envi_dir': pushing disabled"
    fi

    "$envi_dir/setup/run_all.sh" "$@"
}

main "$@"
