from envi.args.argument_desc import ArgumentDesc
from envi.args.argument_type import ArgumentType
from envi.args.option_desc import OptionDesc
from envi.args.state_machine import ArgumentStateMachine
from envi.type.undefined import Undefined

import sys
from types import SimpleNamespace
from typing import Any, NoReturn


# The word that asks for completions: TOOL [WORD...] --COMPLETE WORD... CURRENT_WORD.
# Words before it come from an alias. See static/completion.sh.
COMPLETE_OPTION = "--COMPLETE"

EXIT_USAGE = 2


class ArgumentError(ValueError):
    """A command line that doesn't fit the arguments and options."""


class ArgumentParser:
    """
    Parses a tool's command line and completes it for bash.

    A tool calls parse_or_exit(): it answers "--COMPLETE" requests from
    static/completion.sh, prints help for -h/--help and reports wrong command
    lines. -h,--help is added unless the tool has its own --help.
    """

    def __init__(self,
                 program: str,
                 arguments: list[ArgumentDesc],
                 options: list[OptionDesc],
                 desc: str | None = None,
                 epilog: str | None = None):
        self._program = program
        self._arguments = arguments
        self._options = list(options)
        self._desc = desc
        self._epilog = epilog

        if not any(option.long_name == "--help" for option in self._options):
            short_names = {option.short_name for option in self._options}
            self._options.append(OptionDesc(
                name  = "--help" if "-h" in short_names else "-h,--help",
                type_ = ArgumentType.Flag,
                desc  = "Print help and exit",
            ))

        self._check_names_unique()
        self._check_arguments()

    @property
    def program(self) -> str:
        return self._program

    def _check_names_unique(self) -> None:
        seen_names: set[str] = set()

        for option in self._options:
            for name in option.names:
                if name in seen_names:
                    raise ValueError(f"Option name {name} is not unique")
                seen_names.add(name)

    def _check_arguments(self) -> None:
        for argument in self._arguments[:-1]:
            if argument.multiple:
                raise ValueError(f"Only the last argument can be multiple, not {argument.name}")

    def get_option(self, name: str) -> OptionDesc | None:
        """
        The option by its short or long name.
        """
        return next((option for option in self._options if name in option.names), None)

    def parse_or_exit(self, argv: list[str] | None = None) -> SimpleNamespace:
        """
        Parse argv, sys.argv[1:] by default. Exit after printing completions for
        "[WORD...] --COMPLETE WORD...", after printing help, or with EXIT_USAGE
        after a wrong command line.
        """
        if argv is None:
            argv = sys.argv[1:]

        # An alias can put fixed words before it, e.g. "tool -c find --COMPLETE ...":
        # they're completed as if typed.
        if COMPLETE_OPTION in argv:
            index = argv.index(COMPLETE_OPTION)
            for completion in self.complete(argv[:index] + argv[index + 1:]):
                print(completion)
            sys.exit(0)

        try:
            args = self.parse(argv)
        except ArgumentError as e:
            self._exit_with_error(str(e))

        if args.help:
            print(self.help(), end="")
            sys.exit(0)

        return args

    def _exit_with_error(self, message: str) -> NoReturn:
        print(f"{self._program}: {message}", file=sys.stderr)
        print(f"Try '{self._program} --help'.", file=sys.stderr)
        sys.exit(EXIT_USAGE)

    def complete(self, words: list[str]) -> list[str]:
        """
        Completions for the last of words, the one being typed. Each is a line:
        the completion, then optionally a TAB and a description. File paths come
        after a FILE_NAMES_MARKER line.
        """
        if not words:
            return []

        *done, current = words

        state_machine = ArgumentStateMachine(options=self._options, completion=True)
        for word in done:
            state_machine.handle(word)

        if state_machine.state == ArgumentStateMachine.State.OPTION_VALUE_EXPECTED:
            assert state_machine.pending_option is not None
            # Bash makes the "=" of "--name=" a word of its own.
            prefix = "" if current == "=" else current
            return state_machine.pending_option.option.type.complete(prefix)

        if not current.startswith("-"):
            next_argument = self._next_argument(state_machine.arguments)
            if next_argument is not None and (completions := next_argument.type.complete(current)):
                return completions

        return self._complete_options(state_machine, prefix=current)

    def _next_argument(self, given: list[str]) -> ArgumentDesc | None:
        """
        The argument that the next positional word would be.
        """
        available = list(self._arguments)
        for arg in given:
            for index, argument in enumerate(available):
                if argument.accepts(arg):
                    if not argument.multiple:
                        available.pop(index)
                    break
        return available[0] if available else None

    def _complete_options(self, state_machine: ArgumentStateMachine, prefix: str) -> list[str]:
        matched_long_names = state_machine.matched_long_names()

        result: list[str] = []
        for option in self._options:
            if option.long_name in matched_long_names and not option.multiple:
                continue
            # The long name is offered for "", "-" and "--"; a short name only once it's typed.
            name = next((n for n in reversed(option.names) if n.startswith(prefix)), None)
            if name is not None:
                result.append(name + (f"\t{option.desc}" if option.desc is not None else ""))
        return result

    def parse(self, argv: list[str]) -> SimpleNamespace:
        """
        Parse the words after the program name. Raise ArgumentError for a wrong
        command line. With --help given, nothing else is checked.
        """
        state_machine = ArgumentStateMachine(options=self._options)

        for arg in argv:
            state_machine.handle(arg)

        result: dict[str, Any] = {}

        help_given = "--help" in state_machine.matched_long_names()

        try:
            self._parse_options(state_machine, result, check=not help_given)
            self._parse_arguments(state_machine, result, check=not help_given)
        except ValueError as e:
            raise ArgumentError(str(e)) from None

        return SimpleNamespace(**result)

    def _parse_options(self, state_machine: ArgumentStateMachine, result: dict[str, Any], check: bool) -> None:
        if check:
            if state_machine.unknown_options:
                raise ValueError(f"Unknown option {state_machine.unknown_options[0]}")
            if state_machine.pending_option is not None:
                raise ValueError(f"Missing value of option {state_machine.pending_option.name}")

        matched_long_names: set[str] = set()

        for matched_option in state_machine.matched_options:
            option = matched_option.option
            value = True if option.is_flag() else option.cast(matched_option.value, name=matched_option.name)

            if option.long_name in matched_long_names:
                if not option.multiple:
                    raise ValueError(f"Option {option.long_name} is given more than once")
                result[option.to_key()].append(value)
            else:
                result[option.to_key()] = [value] if option.multiple else value

            matched_long_names.add(option.long_name)

        for option in self._options:
            if option.long_name in matched_long_names:
                continue
            if option.is_flag():
                result[option.to_key()] = False
            elif option.default is not Undefined:
                value = option.cast(option.default)
                result[option.to_key()] = [value] if option.multiple and value is not None else value
            elif check:
                raise ValueError(f"Missing option {option.long_name}")
            else:
                result[option.to_key()] = None

    def _parse_arguments(self, state_machine: ArgumentStateMachine, result: dict[str, Any], check: bool) -> None:
        unmatched = list(self._arguments)

        for arg in state_machine.arguments:
            for index, argument in enumerate(unmatched):
                if argument.accepts(arg):
                    if argument.multiple:
                        result.setdefault(argument.to_key(), []).append(argument.cast(arg))
                    else:
                        result[argument.to_key()] = argument.cast(arg)
                        unmatched.pop(index)
                    break
            else:
                if check:
                    raise ValueError(f"Unexpected argument {arg!r}")

        missing: list[str] = []
        for argument in unmatched:
            if argument.to_key() in result:
                continue  # A multiple argument that got values
            if argument.default is not Undefined:
                value = argument.cast(argument.default)
                result[argument.to_key()] = [value] if argument.multiple and value is not None else value
            elif check:
                missing.append(argument.name)
            else:
                result[argument.to_key()] = None

        if missing:
            raise ValueError(f"Missing {', '.join(missing)}")

    def help(self) -> str:
        """The help text, ending with a newline."""
        usage = [self._program]
        if self._options:
            usage.append("[OPTIONS]")
        for argument in self._arguments:
            name = f"{argument.name}..." if argument.multiple else argument.name
            usage.append(name if argument.required else f"[{name}]")

        lines = [f"Usage: {' '.join(usage)}"]

        if self._desc:
            lines += ["", self._desc]

        if self._arguments:
            lines += ["", "Arguments:"]
            lines += self._help_table([(argument.name, argument.desc, argument.type) for argument in self._arguments])

        lines += ["", "Options:"]
        lines += self._help_table([
            (
                ", ".join(option.names) + ("" if option.is_flag() else f" {option.type.METAVAR}"),
                self._option_desc(option),
                option.type,
            )
                for option in self._options
        ])

        if self._epilog:
            lines += ["", self._epilog]

        return "\n".join(lines) + "\n"

    @classmethod
    def _option_desc(cls, option: OptionDesc) -> str | None:
        if option.is_flag() or option.default is Undefined or option.default is None:
            return option.desc
        default = f"(default: {option.default})"
        return f"{option.desc} {default}" if option.desc else default

    @classmethod
    def _help_table(cls, rows: list[tuple[str, str | None, ArgumentType]]) -> list[str]:
        width = max(len(name) for name, _, _ in rows)
        lines: list[str] = []
        for name, desc, type_ in rows:
            lines.append(f"  {name:<{width}}  {desc or ''}".rstrip())
            lines += [f"  {'':<{width}}    {line}" for line in type_.help_lines()]
        return lines
