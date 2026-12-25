# envi shell settings. Sourced from ~/.bashrc, see setup/03_bash/run.sh.

ENVI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENVI_PYTHON="$HOME/.envi/venv/bin/python"


alias grep="grep --color=auto --exclude-dir=.git --exclude-dir=build --exclude-dir=cmake-build-debug --binary-files=without-match"

alias activate="source .venv/bin/activate"

# A function, not an alias: "envi reload", and "envi update" at its end, reload this file in the
# current shell, which a script can't do.
envi() {
    if [[ "$*" != "reload" ]]; then
        "$ENVI_DIR/bash/envi.sh" "$@" || return
        [[ "${1:-}" == "update" ]] || return 0
    fi

    if [[ ! -f "$ENVI_DIR/static/bashrc.sh" ]]; then
        echo "Can't reload: no file '$ENVI_DIR/static/bashrc.sh'" >&2
        return 1
    fi
    source "$ENVI_DIR/static/bashrc.sh"
    echo "Reloaded '$ENVI_DIR/static/bashrc.sh' in this shell" >&2
}
complete -W "update reload --version --help" envi

alias git-diff-and-add="$ENVI_PYTHON $ENVI_DIR/python/git_diff_and_add.py"
alias git-push-feature="$ENVI_DIR/bash/git_push_feature.sh"
alias git-merge-master="$ENVI_DIR/bash/git_merge_master.sh"
alias got="$ENVI_PYTHON $ENVI_DIR/python/git_console.py"

# A function, not an alias: the chosen `git commit -m ...` goes into this shell's history.
git-commit-ai() {
    local history_file
    history_file="$(mktemp)"
    ENVI_GIT_COMMIT_AI_HISTFILE="$history_file" "$ENVI_PYTHON" "$ENVI_DIR/python/git_commit_ai.py" "$@"
    local status=$?
    if [[ -s "$history_file" ]]; then
        history -s "$(cat "$history_file")"
    fi
    rm -f "$history_file"
    return $status
}

if [[ -f "$ENVI_DIR/static/completion.sh" ]]; then
    source "$ENVI_DIR/static/completion.sh"
fi

alias icat="$ENVI_PYTHON $ENVI_DIR/python/image_cat.py"
alias dude="$ENVI_PYTHON $ENVI_DIR/python/dude.py"
if declare -F _envi_complete >/dev/null; then
    complete -F _envi_complete icat dude
fi

# Runs a command, then turns globbing back on. For aliases that start with
# "set -f; _envi_noglob": the alias turns globbing off before bash expands
# the arguments, so "ff *.py" passes *.py to the tool as it is.
_envi_noglob() {
    local rc=0
    "$@" || rc=$?
    set +f
    return "$rc"
}

_ENVI_FUZZY_FIND="_envi_noglob $ENVI_PYTHON $ENVI_DIR/python/fuzzy_find.py"
alias ff="set -f; $_ENVI_FUZZY_FIND -c find"
alias ffind="set -f; $_ENVI_FUZZY_FIND -c find"
alias vf="set -f; $_ENVI_FUZZY_FIND -c vim"
alias vimf="set -f; $_ENVI_FUZZY_FIND -c vim"
alias grepf="set -f; $_ENVI_FUZZY_FIND -c grep"
alias grepvim="set -f; $_ENVI_FUZZY_FIND -c grepvim"
alias replacef="set -f; $_ENVI_FUZZY_FIND -c replace"
if declare -F _envi_complete >/dev/null; then
    complete -F _envi_complete ff ffind vf vimf grepf grepvim replacef
fi
unset _ENVI_FUZZY_FIND

export ENVI_FFIND_CACHE_DIR=~/.envi/cache/ffind
export ENVI_FFIND_CACHE_MIN_ENTRIES=1000
export ENVI_FFIND_CACHE_MIN_DURATION=0.1
export ENVI_FFIND_CACHE_MAX_LIFETIME=300
export ENVI_FFIND_SKIP_SUBDIRS=.buildozer:.git:.mypy_cache:.svn:__pycache__:CMakeFiles:dist-newstyle:htmlcov:node_modules:venv
export ENVI_FFIND_EXCLUDE_GLOBS='*.pyc:*.so:*.swp'
export ENVI_FFIND_DEBUG=1

if command -v pygmentize >/dev/null 2>&1; then
    alias ccat="pygmentize -g"
fi

if [[ -n "${TERMUX_VERSION:-}" ]]; then
    PS1='\[\e[34;1m\]\w\[\e[0m\]\[\e[36;1m\]\$\[\e[0m\] '
fi
