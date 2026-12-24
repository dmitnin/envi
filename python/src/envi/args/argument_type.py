from envi.args.completer.directory import CompleterDirectory
from envi.args.completer.file import CompleterFile

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, ClassVar, cast, override


# The first line of completions that are file paths: the bash side then quotes them as file names.
FILE_NAMES_MARKER = "__FILE_NAMES__"


class ArgumentType(ABC):
    """How a value of an argument or an option is checked, converted and completed."""

    # Placeholder for the value in help, e.g. "--width N".
    METAVAR: ClassVar[str] = "VALUE"

    # Filled in at the end of the module.
    Flag:      ClassVar["ArgumentTypeFlag"]
    String:    ClassVar["ArgumentTypeString"]
    Char:      ClassVar["ArgumentTypeChar"]
    Integer:   ClassVar["ArgumentTypeInteger"]
    Float:     ClassVar["ArgumentTypeFloat"]
    Select:    ClassVar[type["ArgumentTypeSelect"]]
    File:      ClassVar[type["ArgumentTypeFile"]]
    Directory: ClassVar[type["ArgumentTypeDirectory"]]

    def is_flag(self) -> bool:
        return False

    def complete(self, prefix: str) -> list[str]:
        """Completions for a value that starts with prefix, each optionally followed by a TAB and a description."""
        return []

    def help_lines(self) -> list[str]:
        """Extra lines for help, e.g. the choices."""
        return []

    @abstractmethod
    def cast(self, value: str) -> Any:
        """Convert a value from the command line, or raise ValueError saying what's expected."""


class ArgumentTypeFlag(ArgumentType):
    """An option without a value: True when given, False otherwise."""

    @override
    def is_flag(self) -> bool:
        return True

    @override
    def cast(self, value: str) -> bool:
        return True


class ArgumentTypeString(ArgumentType):
    @override
    def cast(self, value: str) -> str:
        return value


class ArgumentTypeChar(ArgumentType):
    METAVAR = "CHAR"

    @override
    def cast(self, value: str) -> str:
        if len(value) != 1:
            raise ValueError("a single character is expected")
        return value


class ArgumentTypeInteger(ArgumentType):
    METAVAR = "N"

    @override
    def cast(self, value: str) -> int:
        try:
            return int(value)
        except ValueError:
            raise ValueError("an integer is expected") from None


class ArgumentTypeFloat(ArgumentType):
    METAVAR = "X"

    @override
    def cast(self, value: str) -> float:
        try:
            return float(value)
        except ValueError:
            raise ValueError("a number is expected") from None


class ArgumentTypeSelect(ArgumentType):
    """
    One of named choices. choices maps "name[,alias...]" to a value, or to a
    (value, description) tuple.
    """

    METAVAR = "NAME"

    @dataclass(frozen=True)
    class Choice:
        name:    str
        aliases: list[str]
        value:   Any
        desc:    str | None

        @property
        def names(self) -> list[str]:
            return [self.name, *self.aliases]

        def complete(self, prefix: str) -> str | None:
            """The first of the names that starts with prefix, with the description."""
            for name in self.names:
                if name.startswith(prefix):
                    return name + (f"\t{self.desc}" if self.desc is not None else "")
            return None

        def matches(self, name: str) -> bool:
            return name in self.names

    def __init__(self, choices: dict[str, Any]):
        self._choices: list[ArgumentTypeSelect.Choice] = []

        seen_names: set[str] = set()

        for key, mapped in choices.items():
            if not re.match(r"^[^\s,]+(?:,[^\s,]+)*$", key):
                raise ValueError(f"Invalid choice name {key!r}")

            names = key.split(",")

            for name in names:
                if name in seen_names:
                    raise ValueError(f"Duplicate choice {name!r}")
                seen_names.add(name)

            # A choice maps to its value, or to a pair (value, description)
            if isinstance(mapped, tuple):
                value, desc = cast(tuple[Any, str | None], mapped)
            else:
                value, desc = mapped, None

            self._choices.append(
                ArgumentTypeSelect.Choice(
                    name    = names[0],
                    aliases = names[1:],
                    value   = value,
                    desc    = desc,
                )
            )

    @override
    def complete(self, prefix: str) -> list[str]:
        return [c for c in (choice.complete(prefix) for choice in self._choices) if c is not None]

    @override
    def help_lines(self) -> list[str]:
        width = max(len(", ".join(choice.names)) for choice in self._choices)
        return [
            f"{', '.join(choice.names):<{width}}  {choice.desc or ''}".rstrip()
                for choice in self._choices
        ]

    @override
    def cast(self, value: str) -> Any:
        for choice in self._choices:
            if choice.matches(value):
                return choice.value
        names = ", ".join(choice.name for choice in self._choices)
        raise ValueError(f"one of {names} is expected")


class ArgumentTypeFile(ArgumentType):
    """A path to a file. Completion offers the files whose names match a pattern, see CompleterFile."""

    METAVAR = "FILE"

    def __init__(self,
                 regex_pattern: str | re.Pattern[str] | None = None,
                 glob_pattern: str | None = None,
                 skip_dirs: set[str] | None = None,
                 max_scanned_entries: int | None = None):
        self._completer = CompleterFile(
            regex_pattern       = regex_pattern,
            glob_pattern        = glob_pattern,
            skip_dirs           = skip_dirs,
            max_scanned_entries = max_scanned_entries,
        )

    @override
    def complete(self, prefix: str) -> list[str]:
        completions = self._completer.complete(arg=prefix)
        return [FILE_NAMES_MARKER, *completions] if completions else []

    @override
    def cast(self, value: str) -> str:
        if not value:
            raise ValueError("a file path is expected")
        return value


class ArgumentTypeDirectory(ArgumentType):
    METAVAR = "DIR"

    def __init__(self, skip_dirs: set[str] | None = None):
        self._completer = CompleterDirectory(skip_dirs=skip_dirs)

    @override
    def complete(self, prefix: str) -> list[str]:
        completions = self._completer.complete(arg=prefix)
        return [FILE_NAMES_MARKER, *completions] if completions else []

    @override
    def cast(self, value: str) -> str:
        if not value:
            raise ValueError("a directory path is expected")
        return value


ArgumentType.Flag      = ArgumentTypeFlag()
ArgumentType.String    = ArgumentTypeString()
ArgumentType.Char      = ArgumentTypeChar()
ArgumentType.Integer   = ArgumentTypeInteger()
ArgumentType.Float     = ArgumentTypeFloat()
ArgumentType.Select    = ArgumentTypeSelect
ArgumentType.File      = ArgumentTypeFile
ArgumentType.Directory = ArgumentTypeDirectory
