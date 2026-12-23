# Bash completion for envi's Python tools. Sourced by static/bashrc.sh.
#
# A tool built on envi.args.ArgumentParser answers `TOOL --COMPLETE WORD...`,
# where the last word is the one being completed, with one completion per
# line: the completion, then optionally a TAB and a description. A first line
# __FILE_NAMES__ marks the completions as file paths, for bash to quote.
#
# Register a tool, or an alias that runs one:  complete -F _envi_complete TOOL

_ENVI_COMPLETION_COLOR="\e[1m"  # Bold
_ENVI_COMPLETION_HINT_COLOR="\e[34m"  # Blue
_ENVI_COMPLETION_RESET="\e[0m"

# Print completions with their descriptions to stderr, aligned in two columns.
# Usage: _envi_print_completion_hints LINE...
_envi_print_completion_hints() {
    local line width=0
    local has_hints=0

    for line in "$@"; do
        local completion="${line%%$'\t'*}"
        (( ${#completion} > width )) && width=${#completion}
        [[ "$line" == *$'\t'* ]] && has_hints=1
    done

    (( has_hints )) || return 0

    printf '\n' >&2
    for line in "$@"; do
        local completion="${line%%$'\t'*}" hint=""
        [[ "$line" == *$'\t'* ]] && hint="${line#*$'\t'}"
        printf "${_ENVI_COMPLETION_COLOR}%-*s${_ENVI_COMPLETION_RESET}  ${_ENVI_COMPLETION_HINT_COLOR}%s${_ENVI_COMPLETION_RESET}\n" \
            "$width" "$completion" "$hint" >&2
    done
}

_envi_complete() {
    local -a cmd
    if [[ -n "${BASH_ALIASES[$1]+set}" ]]; then
        # The alias's last command, e.g. after "set -f;", without the _envi_noglob wrapper.
        read -ra cmd <<< "${BASH_ALIASES[$1]##*;}"
        [[ "${cmd[0]:-}" == "_envi_noglob" ]] && cmd=("${cmd[@]:1}")
    else
        cmd=("$1")
    fi

    # The words up to and including the one being completed.
    local out
    if ! out="$("${cmd[@]}" --COMPLETE "${COMP_WORDS[@]:1:COMP_CWORD}" 2>/dev/null < /dev/null)"; then
        compopt -o default
        return 0
    fi

    local -a lines=()
    [[ -n "$out" ]] && mapfile -t lines <<< "$out"

    if [[ "${lines[0]:-}" == "__FILE_NAMES__" ]]; then
        lines=("${lines[@]:1}")
        compopt -o filenames
    fi

    # Nothing to offer: fall back to bash's own completion of file names.
    if (( ${#lines[@]} == 0 )); then
        compopt -o default
        return 0
    fi

    # The tool has filtered by the typed prefix already. COMPREPLY gets the completions only.
    COMPREPLY=("${lines[@]%%$'\t'*}")

    # On the second TAB, which lists the completions, also show their descriptions.
    if (( ${#lines[@]} > 1 && COMP_TYPE == 63 )); then
        _envi_print_completion_hints "${lines[@]}"
    fi
}
