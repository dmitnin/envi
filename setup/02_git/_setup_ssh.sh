#!/bin/bash
#
# Set up SSH access to Bitbucket and GitHub: keys, SSH config, permissions.
#
# Re-running heals the setup: each host's file in ~/.ssh/config.d/ is rewritten
# from scratch and permissions are fixed. Existing keys are kept, and
# ~/.ssh/config only gets one Include line at its top.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/../../bash/lib/log.sh"


SSH_DIR="$HOME/.ssh"
SSH_CONFIG="$SSH_DIR/config"
SSH_CONFIG_DIR="$SSH_DIR/config.d"
# Picks up every file in config.d/, including ones added there later by hand.
INCLUDE_LINE="Include ~/.ssh/config.d/*"

# Key name, SSH host, page to add the key on.
HOSTS=(
    "bitbucket ssh.bitbucket.org https://bitbucket.org/account/settings/ssh-keys/"
    "github    github.com        https://github.com/settings/keys"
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

# Rewritten on every run, so a damaged or outdated entry is healed.
write_host_config() {
    local name="$1"
    local host="$2"
    local config_path="$SSH_CONFIG_DIR/$name"
    local content

    # IdentitiesOnly: offer only this key, since an agent full of others can hit
    # the server's retry limit.
    content="Host $host
    User git
    IdentityFile ~/.ssh/$name
    IdentitiesOnly yes"

    if [[ -f "$config_path" ]] && [[ "$(cat "$config_path")" == "$content" ]]; then
        log_info_dim "File '$config_path' is up to date"
    else
        echo "$content" > "$config_path"
        log_info "File '$config_path' written"
    fi
}

# The Include must come before any Host entry to apply to all hosts.
add_include() {
    if grep -Fxq "$INCLUDE_LINE" "$SSH_CONFIG"; then
        log_info_dim "File '$SSH_CONFIG' already includes '$SSH_CONFIG_DIR/*'"
        return 0
    fi

    local tmp
    tmp="$(mktemp "$SSH_DIR/config.XXXXXX")"
    {
        echo "$INCLUDE_LINE"
        if [[ -s "$SSH_CONFIG" ]]; then
            echo
            cat "$SSH_CONFIG"
        fi
    } > "$tmp"
    chmod 600 "$tmp"
    mv "$tmp" "$SSH_CONFIG"

    log_info "File '$SSH_CONFIG' now includes '$SSH_CONFIG_DIR/*'"
}

# SSH ignores a private key that others can read, which ends in "Permission denied".
fix_permissions() {
    local entry name host url

    chmod 700 "$SSH_DIR" "$SSH_CONFIG_DIR"
    chmod 600 "$SSH_CONFIG"

    for entry in "${HOSTS[@]}"; do
        read -r name host url <<< "$entry"
        chmod 600 "$SSH_DIR/$name" "$SSH_CONFIG_DIR/$name"
        chmod 644 "$SSH_DIR/$name.pub"
    done
}

# Bitbucket moved SSH from bitbucket.org to ssh.bitbucket.org; the old host refuses SSH.
# Rewrite old URLs on the fly so existing clones keep working unchanged.
heal_old_bitbucket_urls() {
    git config --global url."git@ssh.bitbucket.org:".insteadOf "git@bitbucket.org:"
    log_info "Git rewrites 'git@bitbucket.org:' URLs to 'git@ssh.bitbucket.org:'"

    if grep -qiE "^[[:space:]]*Host[[:space:]](.*[[:space:]])?bitbucket\.org([[:space:]]|$)" "$SSH_CONFIG"; then
        log_warning "File '$SSH_CONFIG' has an entry for 'bitbucket.org', which no longer accepts SSH: it can be removed"
    fi
}

# Needs the key added on the host's site first. On the first connection ssh shows
# the host's fingerprint: compare it with the one the host publishes before 'yes'.
test_connections() {
    local entry name host url answer=""

    echo -n "Add the keys above, then press Enter to test the connections [Yn]: " >&2
    if ! read -r answer 2>/dev/null < /dev/tty; then
        log_info_dim "No terminal, connection test skipped"
        return 0
    fi
    if [[ "$answer" == [nN]* ]]; then
        log_info_dim "Connection test skipped"
        return 0
    fi

    for entry in "${HOSTS[@]}"; do
        read -r name host url <<< "$entry"
        log_info "Testing 'ssh -T git@$host'..."
        # The hosts greet and close, with a non-zero exit code even on success.
        ssh -T "git@$host" < /dev/null || true
    done
}


mkdir -p "$SSH_DIR" "$SSH_CONFIG_DIR"
touch "$SSH_CONFIG"

for entry in "${HOSTS[@]}"; do
    read -r name host url <<< "$entry"
    create_key "$SSH_DIR/$name"
    write_host_config "$name" "$host"
done

add_include
fix_permissions
heal_old_bitbucket_urls

echo >&2
for entry in "${HOSTS[@]}"; do
    read -r name host url <<< "$entry"
    log_info "Public key for '$host', add it on $url"
    cat "$SSH_DIR/$name.pub" >&2
    echo >&2
done

test_connections
