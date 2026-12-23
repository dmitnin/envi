#!/bin/bash
#
# Set up vim: download plugins and link ~/.vimrc to envi's static/vimrc.
#
# The vimrc loads each plugin only if its directory exists, so a plugin that
# fails to download leaves vim working without it.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
source "$REPO_DIR/bash/lib/utils.sh"


PLUGIN_DIR="$HOME/.vim/bundle"

# Directory name (as static/vimrc expects it), repository URL.
PLUGINS=(
    "ctrlp.vim    https://github.com/ctrlpvim/ctrlp.vim.git"
    "nerdtree.vim https://github.com/preservim/nerdtree.git"
    "haskell.vim  https://github.com/neovimhaskell/haskell-vim.git"
)


download_plugin() {
    local dir_name="$1"
    local url="$2"
    local dir_path="$PLUGIN_DIR/$dir_name"

    if [[ -d "$dir_path" ]] && [[ -n "$(ls -A "$dir_path")" ]]; then
        log_info_dim "Plugin '$dir_path' already exists"
        return 0
    fi

    log_info "Downloading plugin '$url' to '$dir_path'..."
    rm -rf "$dir_path"
    git clone -q --depth 1 "$url" "$dir_path" < /dev/null \
        || log_warning "Failed to download plugin '$url', skipped"
}


mkdir -p "$PLUGIN_DIR"

for entry in "${PLUGINS[@]}"; do
    read -r dir_name url <<< "$entry"
    download_plugin "$dir_name" "$url"
done

link_file "$REPO_DIR/static/vimrc" "$HOME/.vimrc"
