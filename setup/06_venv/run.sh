#!/bin/bash
#
# Create envi's Python virtual environment in ~/.envi/venv.
#
# The venv is built with the newest Python 3.12 or later that's installed. A
# venv that's broken or built with an older Python is rebuilt. The venv can
# import envi's Python modules from python/src through the file envi.pth,
# and gets an up-to-date pip and the packages listed in requirements.txt.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$REPO_DIR/bash/lib/log.sh"


VENV_DIR="$HOME/.envi/venv"
REQUIREMENTS_FILE="$SCRIPT_DIR/requirements.txt"
PYTHON_SRC_DIR="$REPO_DIR/python/src"

# Newest first; plain python3 last, as it may be an older system Python.
PYTHON_CANDIDATES=(python3.14 python3.13 python3.12 python3)


# Succeed if the given Python is 3.12 or later.
is_python_supported() {
    "$1" -c 'import sys; sys.exit(sys.version_info < (3, 12))' 2>/dev/null
}

find_python() {
    local candidate

    for candidate in "${PYTHON_CANDIDATES[@]}"; do
        if command -v "$candidate" >/dev/null && is_python_supported "$candidate"; then
            command -v "$candidate"
            return 0
        fi
    done

    log_error_and_exit "No Python 3.12 or later found, tried: ${PYTHON_CANDIDATES[*]}"
}

create_venv() {
    local venv_python="$VENV_DIR/bin/python"
    local python

    if [[ -e "$VENV_DIR" && ! -f "$VENV_DIR/pyvenv.cfg" ]]; then
        log_error_and_exit "'$VENV_DIR' exists but isn't a Python venv: move it away and run again"
    fi

    if [[ -x "$venv_python" ]] && is_python_supported "$venv_python"; then
        log_info_dim "Venv '$VENV_DIR' already exists: $("$venv_python" --version)"
        return 0
    fi

    python="$(find_python)"
    if [[ -e "$VENV_DIR" ]]; then
        log_info "Rebuilding venv '$VENV_DIR' with '$python': it's broken or its Python is older than 3.12"
    else
        log_info "Creating venv '$VENV_DIR' with '$python' ($("$python" --version))..."
    fi

    mkdir -p "$(dirname "$VENV_DIR")"
    "$python" -m venv --clear "$VENV_DIR"
}

upgrade_pip() {
    "$VENV_DIR/bin/python" -m pip install --quiet --upgrade pip < /dev/null
    log_info_dim "Pip is up to date: $("$VENV_DIR/bin/python" -m pip --version | cut -d' ' -f1-2)"
}

# Point the venv at envi's Python modules. Python skips a path in a .pth
# file that doesn't exist, so this is harmless before python/src is added.
write_pth_file() {
    local site_dir pth_file

    site_dir="$("$VENV_DIR/bin/python" -c 'import sysconfig; print(sysconfig.get_path("purelib"))')"
    pth_file="$site_dir/envi.pth"

    if [[ "$(cat "$pth_file" 2>/dev/null || true)" == "$PYTHON_SRC_DIR" ]]; then
        log_info_dim "File '$pth_file' already points at '$PYTHON_SRC_DIR'"
        return 0
    fi

    echo "$PYTHON_SRC_DIR" > "$pth_file"
    log_info "File '$pth_file' now points at '$PYTHON_SRC_DIR'"
}

install_requirements() {
    if ! grep -qvE '^[[:space:]]*(#|$)' "$REQUIREMENTS_FILE"; then
        log_info_dim "No packages listed in '$REQUIREMENTS_FILE'"
        return 0
    fi

    log_info "Installing packages from '$REQUIREMENTS_FILE'..."
    "$VENV_DIR/bin/python" -m pip install --quiet --disable-pip-version-check \
        -r "$REQUIREMENTS_FILE" < /dev/null
    log_info "Packages installed"
}


create_venv
upgrade_pip
write_pth_file
install_requirements
