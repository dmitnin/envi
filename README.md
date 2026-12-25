# envi

Scripts, settings and small tools for setting up and using my machines: Debian, Ubuntu and Xubuntu,
RHEL 9, and Termux on Android. Mainly for myself, but anyone is welcome to read, borrow or install it.

## Install

```bash
curl -fsSL https://dmitnin.github.io/envi/install.sh | bash
```

This clones envi into `~/.envi/src` and runs all setup steps. It's a read-only install: no SSH keys,
no git identity, and pushing is disabled. The OS is detected; to choose one, pass it on:
`... | bash -s -- debian` (`debian`, `xubuntu`, `redhat` or `termux`).

To update later, run `envi update`: it pulls the latest envi, runs the setup steps again and
reloads the aliases and settings in the current shell.

`install_dev.sh` is for a machine where envi itself is developed: it clones into `~/prj/envi`, sets
up the git identity and SSH keys, and pushes over SSH.

### What setup does

The steps in `setup/` run in order, and each one is safe to run again: it leaves alone what's already
done and never overwrites your own files.

| Step | What it does |
|---|---|
| `01_packages` | Installs the system packages that are missing; sudo is asked for only then |
| `02_git` | Configures git; on a dev install also the identity and SSH keys |
| `03_bash` | Adds one line to `~/.bashrc` that sources `static/bashrc.sh` |
| `04_vim` | Downloads the vim plugins and links `~/.vimrc` to `static/vimrc` |
| `05_sqlite` | Links `~/.sqliterc` to `static/sqliterc` |
| `06_venv` | Creates the Python venv `~/.envi/venv` (Python 3.12 or later) |

`setup/run_all.sh` runs them all again, e.g. to heal a broken setup.

## Commands

After setup, a new shell has these:

| Command | What it does |
|---|---|
| `envi` | `envi update` updates envi and its setup, `envi reload` reloads its aliases and settings in the current shell, `envi --version` shows the date and time of its last commit |
| `ff`, `vf`, `grepf`, `grepvim`, `replacef` | Find files by fuzzy patterns, then list them, open them in vim, grep or replace in them |
| `got` | An interactive git console |
| `git-diff-and-add` | Walk through the modified files, and stage, edit or skip each one |
| `git-commit-ai` | Commit the staged changes with a message suggested by AI (needs Claude Code or GitHub Copilot CLI, logged in) |
| `git-push-feature` | Push the current branch, if it's one of your feature branches |
| `git-merge-master` | Merge the latest main branch into the current feature branch |
| `icat` | Show an image in the terminal |
| `dude` | Small tools: `dude setup` re-applies settings that get reset, `dude term` shows terminal colors, `dude unicode` and `dude ascii` find symbols and ASCII art by keywords |

Each takes `--help`. `git-push-feature` and `git-merge-master` need `ENVI_GIT_FEATURE_BRANCHES`, the
globs of your feature branches, e.g. `export ENVI_GIT_FEATURE_BRANCHES='feature/<name>/*:release/*'`.

## Layout

| Folder | What's in it |
|---|---|
| `setup/` | The setup steps, `NN_name/run.sh`, and `test_in_docker.sh`, which tests them in fresh Debian, Ubuntu and RHEL containers |
| `static/` | Files used where they are: `bashrc.sh`, `vimrc`, `sqliterc`, completions |
| `bash/` | Bash scripts behind the commands; `bash/lib/` holds the helpers they source |
| `python/` | The Python tools; their code is in the `envi` package in `python/src/`, tests in `python/test/` |
| `settings/` | Notes on setting up apps by hand, for what setup doesn't do |

Every environment variable envi reads starts with `ENVI_`.

## Tests

```bash
python/run_tests.sh             # Python unit tests; --coverage for an HTML report
setup/test_in_docker.sh         # the install, twice, in fresh containers
```
