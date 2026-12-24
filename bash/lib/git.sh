# Git helpers for the git-* commands. Source this file, don't run it; source log.sh first.

# Prints the comment at the top of the script $1, below its #! line, without the leading '# '.
print_script_help() {
    sed -n '2,/^[^#]/{/^#/!q;s/^# \{0,1\}//;s/^#$//;p}' "$1" | sed '1{/^$/d}'
}

# Prints the current branch. Exits with an error outside a git work tree or on a detached HEAD.
git_current_branch() {
    if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        log_error_and_exit "Not inside a git work tree."
    fi

    local branch
    if ! branch="$(git symbolic-ref --quiet --short HEAD)"; then
        log_error_and_exit "HEAD is detached: check out a branch first."
    fi
    echo "$branch"
}

# Exits with an error unless the branch $1 is one of your feature branches: its name matches one of the
# colon-separated globs in ENVI_GIT_FEATURE_BRANCHES, e.g. 'feature/<name>/*:release/*'. A * matches
# any characters, / included.
git_require_feature_branch() {
    local branch="$1"

    if [[ -z "${ENVI_GIT_FEATURE_BRANCHES:-}" ]]; then
        log_error_and_exit "ENVI_GIT_FEATURE_BRANCHES is not set. Set the globs of your feature branches in ~/.bashrc, e.g.: export ENVI_GIT_FEATURE_BRANCHES='feature/<name>/*:release/*'"
    fi

    local globs glob
    IFS=":" read -ra globs <<< "$ENVI_GIT_FEATURE_BRANCHES"
    for glob in "${globs[@]}"; do
        # Unquoted on the right of ==, the glob is a pattern, not a string
        if [[ -n "$glob" && "$branch" == $glob ]]; then
            return 0
        fi
    done

    log_error_and_exit "Branch '$branch' matches none of the feature branch globs '$ENVI_GIT_FEATURE_BRANCHES'."
}

# Exits with an error when tracked files have staged or unstaged changes.
git_require_clean_work_tree() {
    if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
        git status --short --untracked-files=no >&2
        log_error_and_exit "There are uncommitted changes: commit or stash them first."
    fi
}

# The main branch of the remote origin, as origin/HEAD names it; master when origin/HEAD is not set.
git_main_branch() {
    local ref
    if ref="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)"; then
        echo "${ref#origin/}"
    else
        echo "master"
    fi
}
