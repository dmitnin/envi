#!/bin/bash
#
# Create SSH keys for Bitbucket and GitHub and add them to ~/.ssh/config.
# Existing keys and config entries are kept.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../lib/bash/log.sh"


SSH_DIR="$HOME/.ssh"
SSH_CONFIG="$SSH_DIR/config"

# Key name, host, real SSH host, page to add the key on.
# Bitbucket serves SSH on ssh.bitbucket.org; the config maps bitbucket.org to it,
# so clone URLs stay git@bitbucket.org:<user>/<repo>.git.
HOSTS=(
    "bitbucket bitbucket.org ssh.bitbucket.org https://bitbucket.org/account/settings/ssh-keys/"
    "github    github.com    github.com        https://github.com/settings/keys"
)


create_key() {
    local key_path="$1"
    local comment

    if [[ -f "$key_path" ]]; then
        log_info_dim "Key '$key_path' already exists"
        return 0
    fi

    comment="$(git config --global --get user.email || echo "$USER@${HOSTNAME:-localhost}")"

    # No passphrase, as before: the key only grants access to the git hosts.
    ssh-keygen -q -t ed25519 -C "$comment" -f "$key_path" -N "" < /dev/null
    log_info "Key '$key_path' created"
}

add_config_entry() {
    local host="$1"
    local real_host="$2"
    local key_path="$3"

    if grep -qE "^Host[[:space:]]+$host([[:space:]]|$)" "$SSH_CONFIG"; then
        log_info_dim "File '$SSH_CONFIG' already has an entry for '$host'"
        return 0
    fi

    # Separate from the previous entry by a blank line.
    if [[ -s "$SSH_CONFIG" ]]; then
        echo >> "$SSH_CONFIG"
    fi

    cat >> "$SSH_CONFIG" <<CONFIG
Host $host
    HostName $real_host
    User git
    IdentityFile $key_path
CONFIG

    log_info "File '$SSH_CONFIG' has a new entry for '$host'"
}

# Needs the key added on the host's site first. On the first connection ssh shows
# the host's fingerprint: compare it with the one the host publishes before 'yes'.
test_connections() {
    local entry name host real_host url

    echo -n "Add the keys above, then press Enter to test the connections (Ctrl+C to skip): " >&2
    if ! read -r 2>/dev/null < /dev/tty; then
        log_info_dim "No terminal, connection test skipped"
        return 0
    fi

    for entry in "${HOSTS[@]}"; do
        read -r name host real_host url <<< "$entry"
        log_info "Testing 'ssh -T git@$host'..."
        # The hosts greet and close, with a non-zero exit code even on success.
        ssh -T "git@$host" < /dev/null || true
    done
}


mkdir -p "$SSH_DIR"
chmod 700 "$SSH_DIR"
touch "$SSH_CONFIG"
chmod 600 "$SSH_CONFIG"

for entry in "${HOSTS[@]}"; do
    read -r name host real_host url <<< "$entry"
    create_key "$SSH_DIR/$name"
    add_config_entry "$host" "$real_host" "$SSH_DIR/$name"
done

echo >&2
for entry in "${HOSTS[@]}"; do
    read -r name host real_host url <<< "$entry"
    log_info "Public key for '$host', add it on $url"
    cat "$SSH_DIR/$name.pub" >&2
    echo >&2
done

test_connections
