# envi shell settings. Sourced from ~/.bashrc, see setup/03_bash/run.sh.

ENVI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"


alias grep="grep --color=auto --exclude-dir=.git --exclude-dir=build --exclude-dir=cmake-build-debug --binary-files=without-match"

alias activate="source .venv/bin/activate"

if command -v pygmentize >/dev/null 2>&1; then
    alias ccat="pygmentize -g"
fi

if [[ -n "${TERMUX_VERSION:-}" ]]; then
    PS1='\[\e[34;1m\]\w\[\e[0m\]\[\e[36;1m\]\$\[\e[0m\] '
fi
