# envi

Scripts, settings and small tools for setting up and using my machines
(Debian, Xubuntu, RHEL 9, Termux on Android).

## This repository is public

Everything committed here can be read by anyone. Never put any of these in a
file, a commit message or a script's output that gets committed:

- Secrets: API keys, tokens, passwords, private keys, OAuth client secrets,
  credential or token files of any kind.
- Personal data: email addresses, phone numbers, postal addresses, personal
  photos, names of people other than in commit authorship.
- Details of my machines and accounts beyond what's needed: home-directory
  paths with a user name (`/home/<user>/...`), host names, IP addresses,
  names of private repositories.
- Anything about an employer: company names, internal URLs and hosts,
  ticket systems, work tools and their settings.

How to keep to this:

- Values like a git name and email are asked for or read from the environment
  at run time, never hard-coded.
- Paths use `$HOME`, `~` or are relative to the repository.
- Stage files by explicit path. Never `git add .` or `git add -A`: the working
  tree can hold private, untracked files.
- Before staging or committing, read the diff for anything listed above. If
  something is found, stop and tell me instead of committing.
- Don't commit or push unless I ask.

Treat files brought in from elsewhere as unreviewed: copy them one by one,
and check each against the list above before it lands here.

## Layout

- `setup/NN_name/` — setup steps, run in order of their two-digit number,
  from broader to more specific. Each step's only public entry point is
  `run.sh`; internal scripts start with `_` (e.g. `_install_debian.sh`).
  - `setup/run_all.sh` — runs all steps.
  - `setup/test_in_docker.sh` — tests the install in fresh Debian, Ubuntu
    and RHEL containers, twice. Test setup changes with it, not on this
    machine.
- `static/` — files used only by reference: linked (e.g. as `~/.vimrc`) or
  sourced (e.g. `static/bashrc.sh` from `~/.bashrc`). Setup never copies or
  generates them. Links point here, never into a numbered step folder.
- `bash/` — bash executables, flat, such as the scripts behind `dude`
  commands.
  - `bash/lib/` — helpers that scripts source, never run (`log.sh`,
    `utils.sh`).
- `python/` — Python, laid out like this:
  - `python/src/envi/` — the `envi` package: generic modules directly under
    `envi.*`, tools' code under `envi.app.*`. The venv `~/.envi/venv` finds it
    through `envi.pth`.
  - `python/test/` — tests, run with `python/run_tests.sh` (`--coverage` for
    an HTML report in `htmlcov/`).
  - `python/*.py` — executables, run with `~/.envi/venv/bin/python`. A big
    tool keeps its code in `envi.app.<tool>` and its executable is a thin
    wrapper.
  - `pyrightconfig.json` — type checking (strict) and import paths for
    pyright and VS Code.
- `settings/` — notes on setting up apps by hand, for what setup doesn't do.

## Environment variables

- Every environment variable that envi reads starts with `ENVI_`. A tool's
  own add the tool's short name: `ENVI_FFIND_SKIP_SUBDIRS` for fuzzy_find.

## Shell scripts

- `#!/bin/bash` and `set -euo pipefail`; log through `bash/lib/log.sh`.
- Every step is safe to run again: it detects what's already done and leaves
  it alone, and it never overwrites a user's existing files.
- Scripts may run as `curl ... | bash`, where stdin is the script itself:
  read user input from `/dev/tty`, and give commands that might read stdin
  `< /dev/null`.
- Shell start-up must never fail: anything sourced from `~/.bashrc` checks
  that a file exists before sourcing it.
- `static/bashrc.sh` is safe to source again: `envi reload` does that in a
  running shell. E.g. a line that extends `PATH` first checks that the entry
  isn't there yet.
- An app's aliases and completions go into `static/bashrc.sh` in the same
  change that adds the app.
- A Python tool built on `envi.args.ArgumentParser` gets bash completion
  from `static/completion.sh`: `complete -F _envi_complete TOOL`.
