from envi.term.utils import readline_prompt

import subprocess


def choose_option(options: list[str], total_count: int) -> int | None:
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

        try:
            user_input = input(readline_prompt(f"Which one from 1 to {option_count}, or 'a' to use all, or 'q' to quit: "))
        except EOFError:
            print()
            return None

        if user_input.lower() == "q":
            return None

        if user_input.lower() == "a":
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


def run_vim(args: list[str]) -> None:
    subprocess.run(["vim", *args])
