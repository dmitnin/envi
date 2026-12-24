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

# Print, one a line, the given dpkg packages (Debian, Ubuntu, Termux) that aren't installed.
# Needs no root, so a setup step can skip sudo when nothing is missing.
missing_dpkg_packages() {
    local package
    for package in "$@"; do
        if [[ "$(dpkg-query -W -f='${db:Status-Abbrev}' "$package" 2>/dev/null)" != "ii "* ]]; then
            echo "$package"
        fi
    done
}

# Print, one a line, the given rpm packages (Red Hat) that aren't installed.
missing_rpm_packages() {
    local package
    for package in "$@"; do
        if ! rpm -q "$package" >/dev/null 2>&1; then
            echo "$package"
        fi
    done
}

# Make LINK_PATH a symlink to TARGET_PATH (an absolute path). Re-running heals it:
# a symlink pointing elsewhere is replaced, and a regular file or directory in
# the way is moved aside to LINK_PATH.bak.<timestamp>, never deleted.
link_file() {
    local target_path="$1"
    local link_path="$2"
    local backup_path

    if [[ ! -e "$target_path" ]]; then
        log_error_and_exit "Can't link '$link_path': target '$target_path' does not exist"
    fi

    if [[ -L "$link_path" ]]; then
        if [[ "$(readlink "$link_path")" == "$target_path" ]]; then
            log_info_dim "Symlink '$link_path' already points to '$target_path'"
            return 0
        fi
        log_info "Symlink '$link_path' pointed to '$(readlink "$link_path")', replacing"
        rm "$link_path"
    elif [[ -e "$link_path" ]]; then
        backup_path="$link_path.bak.$(date +%Y%m%d-%H%M%S)"
        mv "$link_path" "$backup_path"
        log_warning "File '$link_path' was in the way, moved to '$backup_path'"
    fi

    mkdir -p "$(dirname "$link_path")"
    ln -s "$target_path" "$link_path"
    log_info "Symlink created: '$link_path' 🡒 '$target_path'"
}
