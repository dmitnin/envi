#!/usr/bin/env python3
"""
Commit the staged changes with a message written by AI: Claude Code (`claude`)
or GitHub Copilot CLI (`copilot`) reads the staged diff and suggests several
messages in the house style, from terse to detailed; pick one with the arrow
keys and Enter, or quit with q.

Uses the first of the two that is installed, unless --cli names one. Log in to
it beforehand: run `claude` and type /login, or run `copilot login`.

The AI gets no tools: it only reads the diff. Claude Code doesn't save the
session; Copilot has no option for that, so its session, with the diff, stays in
~/.copilot, but isn't synced to the GitHub account.

Run through the shell function git-commit-ai of static/bashrc.sh, the chosen
`git commit -m ...` goes into the shell's history, to run again with the up
arrow, e.g. if a commit hook failed.
"""

from prompt_toolkit import Application
from prompt_toolkit.formatted_text import StyleAndTextTuples
from prompt_toolkit.key_binding import KeyBindings, KeyPressEvent
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import Window
from prompt_toolkit.layout.controls import FormattedTextControl

import argparse
import dataclasses
import os
import re
import shlex
import shutil
import subprocess
import sys
import time


@dataclasses.dataclass(frozen=True)
class Cli:
    """
    An AI command-line tool that reads a prompt on stdin and prints the answer.
    """
    title: str
    command: list[str]


# By the name of the executable, in order of preference.
CLIS = {
    "claude": Cli(
        title   = "Claude Code",
        command = [
            "claude",
            "-p",
            "--model", "haiku",
            "--no-session-persistence",
            "--tools", "",
        ],
    ),
    # Without -p: with it, copilot ignores stdin.
    "copilot": Cli(
        title   = "GitHub Copilot CLI",
        command = [
            "copilot",
            "--silent",
            "--model", "claude-haiku-5.5",
            "--sync-session=off",
            "--available-tools=",
            "--disable-builtin-mcps",
            "--no-custom-instructions",
            "--no-ask-user",
            "--no-color",
        ],
    ),
}
ALTERNATIVES = 5
HISTORY_FILE_ENV = "ENVI_GIT_COMMIT_AI_HISTFILE"
INSTRUCTION = "Select commit message (↑↓ to move, Enter to confirm, q to quit)"


class GitCommitAiError(Exception):
    pass


def get_staged_diff() -> str:
    """
    The diff of the staged changes, empty if nothing is staged.
    """
    result = subprocess.run(["git", "diff", "--cached", "--no-ext-diff"], capture_output=True, text=True)
    if result.returncode != 0:
        raise GitCommitAiError(result.stderr.strip() or "git diff failed")

    return result.stdout


def build_prompt(staged_diff: str, alternatives: int) -> str:
    if alternatives == 1:
        count_instruction = "write the single most suitable commit message."
    else:
        count_instruction = (
            f"write {alternatives} alternative commit messages, numbered 1. 2. etc., each on its own line. "
            "Number 1 is the most terse (summary only); each higher number is progressively more detailed, "
            "naming more of the affected entities."
        )

    return (
        f"Analyze the following git diff and {count_instruction}\n"
        "\n"
        "Follow this exact house style, modelled on the maintainer's own commits:\n"
        "\n"
        "GRAMMAR & FORM\n"
        "- Each message is a single line of English, starting with a capital letter and ending with a period.\n"
        "- Use the imperative mood: start with a verb such as Add, Update, Rename, Remove, Move, Refactor, "
        "Introduce, Change, Replace, Split, Extract, Make, Eliminate, Convert, Fix, Clean up.\n"
        "- Prefer precise, technical, erudite vocabulary over generic phrasing; be concise but descriptive.\n"
        "- Aim for under ~100 characters, but never truncate or abbreviate a needed identifier or file path to fit - "
        "file-rename/-move messages may run long.\n"
        "- Combine several related changes on one line using a period, a semicolon, or a colon followed by "
        "comma-separated clauses (e.g. \"Refactor X: extract Y, encapsulate Z.\").\n"
        "\n"
        "NAMING ENTITIES (most important)\n"
        "- Always precede an identifier with the kind of entity it is: \"class X\", \"struct X\", \"enum X\", "
        "\"method X()\", \"member function X()\", \"function X()\", \"field X\", \"member variable X\", "
        "\"parameter X\", \"item X\", \"type X\", \"module X\", \"config parameter X\", \"test scenario X\".\n"
        "- Use fully-qualified names with their namespaces or packages and class scope (e.g. net::http::Client, "
        "json::Parser::parseValue, envi.term.colors).\n"
        "- Always append () to functions, methods, and member functions.\n"
        "- For new/renamed/moved files, name the full repository-relative path.\n"
        "\n"
        "PHRASING TEMPLATES\n"
        "- Add file <path>.\n"
        "- Rename file <old-path> to <new-path>.\n"
        "- Move file <old-path> to <new-path>.\n"
        "- Split file <path> onto <path-1> and <path-2>.\n"
        "- Rename method X() to Y() in class Z.\n"
        "- Rename class X to Y.\n"
        "- Remove field X from struct Y.\n"
        "- Add parameter X into method Y().\n"
        "- Replace X with Y in class Z.\n"
        "- Extract method X() in class Y.\n"
        "- Extract class X into a separate file.\n"
        "- Add test scenario Suite.CaseName.\n"
        "\n"
        "Examples of real commit messages by the maintainer:\n"
        "  * Add script python/check_clang_format.py.\n"
        "  * Rename class CommandGitFileBase to CommandGitFile.\n"
        "  * Remove parameter requires_text in constructor of class Config.\n"
        "  * Add function readline_prompt() in module envi.term.utils.\n"
        "  * Add member _scan_filter in class Command.\n"
        "  * Fix crash due to a broken pipe in fuzzy_find.\n"
        "  * Replace installation of package python3-coverage with pip module coverage.\n"
        "  * Remove constant COLOR_PALETTE, and classmethods find_nearest_codes() and of_color() from class TermModeAnsi.\n"
        "\n"
        "Output only the commit message(s), nothing else.\n"
        "\n"
        f"{staged_diff}"
    )


def parse_messages(text: str) -> list[str]:
    """
    The messages of the AI's answer, one a line, without their numbers.
    """
    lines = [
        line.strip()
            for line in text.splitlines()
                if line.strip()
    ]

    return [
        re.sub(r"^\d+\.\s*", "", line)
            for line in lines
    ]


def find_cli(name: str | None) -> str:
    """
    The name of the CLI to use: `name` if given, else the first one installed.
    """
    if name is not None:
        if shutil.which(name) is None:
            raise GitCommitAiError(f"{CLIS[name].title} isn't installed: no `{name}` in PATH")
        return name

    for candidate in CLIS:
        if shutil.which(candidate) is not None:
            return candidate

    titles = " nor ".join(cli.title for cli in CLIS.values())
    commands = " or ".join(f"`{candidate}`" for candidate in CLIS)
    raise GitCommitAiError(f"neither {titles} is installed: no {commands} in PATH")


def generate_messages(staged_diff: str, alternatives: int, cli_name: str | None = None) -> list[str]:
    cli_name = find_cli(cli_name)
    cli = CLIS[cli_name]

    print(f"Generating commit messages with {cli.title}...", flush=True)
    started = time.monotonic()

    # The prompt goes in on stdin: as an argument, a large diff would exceed the system's limit.
    result = subprocess.run(
        cli.command,
        input=build_prompt(staged_diff, alternatives),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise GitCommitAiError(f"{cli_name} failed: {result.stderr.strip() or result.stdout.strip()}")

    print(f"Done in {time.monotonic() - started:.1f}s", flush=True)
    return parse_messages(result.stdout)


def pick_message(messages: list[str]) -> str | None:
    """
    The message chosen with the arrow keys and Enter, or None on q, Escape or Ctrl+C.
    """
    index = 0
    chosen: str | None = None

    key_bindings = KeyBindings()

    @key_bindings.add("up")
    def _up(event: KeyPressEvent) -> None:
        nonlocal index
        index = max(index - 1, 0)

    @key_bindings.add("down")
    def _down(event: KeyPressEvent) -> None:
        nonlocal index
        index = min(index + 1, len(messages) - 1)

    @key_bindings.add("enter")
    def _enter(event: KeyPressEvent) -> None:
        nonlocal chosen
        chosen = messages[index]
        event.app.exit()

    @key_bindings.add("q")
    @key_bindings.add("c-c")
    @key_bindings.add("escape")
    def _quit(event: KeyPressEvent) -> None:
        event.app.exit()

    def get_text() -> StyleAndTextTuples:
        text: StyleAndTextTuples = []
        for i, message in enumerate(messages):
            if i == index:
                text.append(("fg:ansiblue bold", f"→ {message}\n"))
            else:
                text.append(("", f"  {message}\n"))
        text.append(("bold", INSTRUCTION))
        return text

    application: Application[None] = Application(
        layout=Layout(Window(FormattedTextControl(get_text), wrap_lines=True)),
        key_bindings=key_bindings,
        full_screen=False,
        mouse_support=False,
    )
    application.run()
    return chosen


def commit(message: str) -> int:
    command = f"git commit -m {shlex.quote(message)}"
    print(f"Committing: {message}")

    returncode = subprocess.run(["git", "commit", "-m", message]).returncode
    if returncode != 0:
        print(f"Commit failed. To retry: {command}")

    # For the shell function git-commit-ai: the command goes into the shell's history.
    history_file = os.environ.get(HISTORY_FILE_ENV)
    if history_file:
        with open(history_file, "w") as file:
            file.write(command + "\n")

    return returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--cli", choices=list(CLIS), help="the AI tool to use (default: the first one installed)")
    args = parser.parse_args(argv)

    try:
        staged_diff = get_staged_diff()
        if staged_diff == "":
            print("No staged changes.")
            return 1

        messages = generate_messages(staged_diff, alternatives=ALTERNATIVES, cli_name=args.cli)
        if not messages:
            print("No commit messages generated.")
            return 1

        message = pick_message(messages)
        if message is None:
            print("Aborted.")
            return 1

        return commit(message)

    except GitCommitAiError as error:
        print(f"git_commit_ai: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
