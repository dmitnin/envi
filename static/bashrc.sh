# envi shell settings. Sourced from ~/.bashrc, see setup/03_bash/run.sh.

ENVI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENVI_PYTHON="$HOME/.envi/venv/bin/python"


alias grep="grep --color=auto --exclude-dir=.git --exclude-dir=build --exclude-dir=cmake-build-debug --binary-files=without-match"

alias activate="source .venv/bin/activate"

alias git-diff-and-add="$ENVI_PYTHON $ENVI_DIR/python/git_diff_and_add.py"
alias got="$ENVI_PYTHON $ENVI_DIR/python/git_console.py"

if [[ -f "$ENVI_DIR/static/completion.sh" ]]; then
    source "$ENVI_DIR/static/completion.sh"
fi

alias icat="$ENVI_PYTHON $ENVI_DIR/python/image_cat.py"
alias dude="$ENVI_PYTHON $ENVI_DIR/python/dude.py"
if declare -F _envi_complete >/dev/null; then
    complete -F _envi_complete icat dude
fi

if command -v pygmentize >/dev/null 2>&1; then
    alias ccat="pygmentize -g"
fi

if [[ -n "${TERMUX_VERSION:-}" ]]; then
    PS1='\[\e[34;1m\]\w\[\e[0m\]\[\e[36;1m\]\$\[\e[0m\] '
fi
