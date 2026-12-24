from envi.app.fuzzy_find.error import FuzzyFindArgumentError
from envi.term.utils import readline_prompt

import os
import subprocess


def choose_option(options: list[str], total_count: int, allow_all: bool) -> int | None:
    """
    Returns an index in `options` of a selected option, or -1 if select all, or None if nothing selected
    """
    option_count = len(options)

    if option_count == 0:
        return None
    elif option_count == 1:
        return 0

    def print_options() -> None:
        print()

        for i in range(option_count):
            print(f"{i + 1}) {options[i]}")

        if total_count > option_count:
            print(f"... {total_count - option_count} more ...")

        print()

    while True:
        print_options()

        if allow_all:
            prompt_all = ", or 'a' to use all"
        else:
            prompt_all = ""

        try:
            user_input = input(readline_prompt(f"Which one from 1 to {option_count}{prompt_all}, or 'q' to quit: "))
        except EOFError:
            print()
            return None

        if user_input.lower() == "q":
            return None

        if allow_all and user_input.lower() == "a":
            return -1

        try:
            chosen = int(user_input)
            if 1 <= chosen <= option_count:
                return chosen - 1
            else:
                print()
                print(f"Dude, an option from 1 to {option_count} :/")
        except ValueError:
            print()
            print("Dude, a numeric option! :/")


def ask_yes_no(question: str) -> bool:
    """
    Asks a question on the terminal. Only "y" or "yes" is a yes: Enter, Ctrl+D or anything else is a no.
    """
    try:
        answer = input(readline_prompt(f"{question} [y/N] "))
    except EOFError:
        print()
        return False

    return answer.strip().lower() in ("y", "yes")


def is_dir(s: str) -> bool:
    return os.path.isdir(s)


def split_dir_and_pattern(words: list[str], command_name: str) -> tuple[str | None, str | None]:
    """
    (DIR, PATTERN) from 0, 1 or 2 words. DIR is the word that is a directory,
    whichever comes first: a single word is DIR if it's a directory, else PATTERN.
    """
    match len(words):
        case 0:
            return (None, None)
        case 1:
            return (words[0], None) if is_dir(words[0]) else (None, words[0])
        case 2:
            for index, word in enumerate(words):
                if is_dir(word):
                    return (word, words[1 - index])
            raise FuzzyFindArgumentError(f"Neither '{words[0]}' nor '{words[1]}' is a directory")
        case _:
            raise FuzzyFindArgumentError(f"Too many arguments for command `{command_name}`: {words}")


def run_vim(args: list[str]) -> None:
    subprocess.run(["vim", *args])
