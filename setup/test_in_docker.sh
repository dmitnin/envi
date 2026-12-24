#!/bin/bash
#
# Test envi's install in fresh containers: as a user with sudo, run install.sh
# the way `curl ... | bash` does (read-only mode), then run it again. The second
# run must succeed without calling sudo, since everything is installed by then.
#
# Usage: test_in_docker.sh [OS...]
#
# OS: debian (trixie), ubuntu (24.04), redhat (UBI 9); all of them by default.
#
# What's tested is a snapshot of the working tree: committed files with their
# staged and unstaged changes, and staged new files. Untracked files are left
# out. The full output of each run goes to a log file, shown on failure.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
source "$REPO_DIR/bash/lib/log.sh"


declare -A IMAGES=(
    [debian]="debian:trixie"
    [ubuntu]="ubuntu:24.04"
    [redhat]="registry.access.redhat.com/ubi9/ubi"
)
ALL_OSES=(debian ubuntu redhat)

# Runs as root in the container: prepares a user with sudo, then installs as that user twice.
read -r -d '' CONTAINER_SCRIPT <<'EOF' || true
set -euo pipefail

if command -v apt-get >/dev/null 2>&1; then
    apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq sudo >/dev/null
else
    yum install -y -q sudo >/dev/null
fi

useradd --create-home --shell /bin/bash envi
echo "envi ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/envi

# A sudo that logs its calls, first in PATH.
cat > /usr/local/bin/sudo <<'SUDO'
#!/bin/bash
echo "$*" >> /tmp/sudo_calls.log
exec /usr/bin/sudo "$@"
SUDO
chmod +x /usr/local/bin/sudo

# The snapshot, owned by the user: git refuses to clone a repository owned by someone else.
cp -a /snapshot /tmp/envi_repo
chown -R envi: /tmp/envi_repo

install_as_user() {
    su - envi -c "cat /tmp/envi_repo/install.sh | ENVI_REPO_URL=/tmp/envi_repo bash" < /dev/null
}

echo "==== Run 1"
install_as_user

echo "==== Run 2"
rm -f /tmp/sudo_calls.log
install_as_user

if [[ -s /tmp/sudo_calls.log ]]; then
    echo "==== FAILED: run 2 called sudo:"
    cat /tmp/sudo_calls.log
    exit 1
fi
echo "==== Run 2 called no sudo"
EOF


# Make a git repository in SNAPSHOT_DIR with one commit: the working tree as described above.
make_snapshot() {
    local snapshot_dir="$1"
    local index_file="$snapshot_dir.index"
    local tree

    # A copy of the index, so that the repository's own one is left alone.
    cp "$(git -C "$REPO_DIR" rev-parse --git-path index)" "$index_file"
    GIT_INDEX_FILE="$index_file" git -C "$REPO_DIR" add --update
    tree="$(GIT_INDEX_FILE="$index_file" git -C "$REPO_DIR" write-tree)"
    rm -f "$index_file"

    mkdir -p "$snapshot_dir"
    git -C "$REPO_DIR" archive "$tree" | tar -x -C "$snapshot_dir"

    git -C "$snapshot_dir" init -q -b master
    git -C "$snapshot_dir" add --all
    git -C "$snapshot_dir" -c user.name=envi-test -c user.email=envi-test@example.invalid \
        commit -q -m "Snapshot of the working tree"
}

test_os() {
    local os="$1"
    local snapshot_dir="$2"
    local log_file="$3"

    log_info "${BOLD}==== $os (${IMAGES[$os]}) ====${RESET}"

    if docker run --rm --volume "$snapshot_dir:/snapshot:ro" "${IMAGES[$os]}" \
            bash -c "$CONTAINER_SCRIPT" > "$log_file" 2>&1 < /dev/null; then
        log_info "$os: both runs succeeded, the second without sudo. Log: $log_file"
        return 0
    fi

    log_warning "$os: FAILED. The end of its log, $log_file:"
    tail -n 30 "$log_file" >&2
    return 1
}

main() {
    local oses=("$@")
    local os work_dir
    local failed=()

    if [[ ${#oses[@]} -eq 0 ]]; then
        oses=("${ALL_OSES[@]}")
    fi
    for os in "${oses[@]}"; do
        if [[ -z "${IMAGES[$os]:-}" ]]; then
            log_error_and_exit "Unknown OS '$os'. Pass any of: ${ALL_OSES[*]}"
        fi
    done

    if ! command -v docker >/dev/null 2>&1; then
        log_error_and_exit "Docker isn't installed, see settings/Docker.md"
    fi

    work_dir="$(mktemp -d -t envi_test_setup.XXXXXX)"
    make_snapshot "$work_dir/snapshot"

    for os in "${oses[@]}"; do
        test_os "$os" "$work_dir/snapshot" "$work_dir/$os.log" || failed+=("$os")
    done

    if [[ ${#failed[@]} -gt 0 ]]; then
        log_error_and_exit "Failed: ${failed[*]}. Logs in $work_dir"
    fi

    # The logs are kept, and the snapshot is removed.
    rm -rf "$work_dir/snapshot"
    log_info "All passed: ${oses[*]}. Logs in $work_dir"
}

main "$@"
