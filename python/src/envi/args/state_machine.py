from envi.args.option_desc import OptionDesc

from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class MatchedOption:
    name:   str  # As given, e.g. "-p" or "--palette"
    value:  str  # "" for a flag
    option: OptionDesc


@dataclass(frozen=True)
class PendingOption:
    """
    An option whose value is the next word.
    """

    name:   str
    option: OptionDesc

    def to_matched(self, value: str) -> MatchedOption:
        return MatchedOption(name=self.name, value=value, option=self.option)


class ArgumentStateMachine:
    """
    Sorts command-line words into options, their values and positional
    arguments, one word at a time. An option's value is the next word, or
    attached: "--name=value" or "-nvalue". After "--" every word is positional.
    """

    class State(Enum):
        INITIAL               = 0
        OPTION_VALUE_EXPECTED = 1

    def __init__(self, options: list[OptionDesc], completion: bool = False):
        """
        In completion, bash splits "--name=value" into "--name", "=" and
        "value", so a lone "=" after an option is skipped.
        """
        self._completion = completion

        self._flag_options:  dict[str, OptionDesc] = {}
        self._value_options: dict[str, OptionDesc] = {}

        for option in options:
            target = self._flag_options if option.is_flag() else self._value_options
            for name in option.names:
                target[name] = option

        # Longest first, so "-ab" with a value isn't taken for "-a" with value "b...".
        self._short_value_names = sorted(
            (name for name in self._value_options if not name.startswith("--")),
            key=len, reverse=True,
        )

        self._state = ArgumentStateMachine.State.INITIAL
        self._pending_option: PendingOption | None = None
        self._only_arguments = False

        self._arguments: list[str] = []
        self._matched_options: list[MatchedOption] = []
        self._unknown_options: list[str] = []

    @property
    def state(self) -> State:
        return self._state

    @property
    def pending_option(self) -> PendingOption | None:
        return self._pending_option

    @property
    def arguments(self) -> list[str]:
        return self._arguments

    @property
    def matched_options(self) -> list[MatchedOption]:
        return self._matched_options

    @property
    def unknown_options(self) -> list[str]:
        return self._unknown_options

    def matched_long_names(self) -> set[str]:
        return {mo.option.long_name for mo in self._matched_options}

    def handle(self, arg: str) -> None:
        match self._state:
            case ArgumentStateMachine.State.INITIAL:
                self._handle_initial(arg)
            case ArgumentStateMachine.State.OPTION_VALUE_EXPECTED:
                assert self._pending_option is not None
                if self._completion and arg == "=":
                    return
                self._matched_options.append(self._pending_option.to_matched(value=arg))
                self._pending_option = None
                self._state = ArgumentStateMachine.State.INITIAL

    def _handle_initial(self, arg: str) -> None:
        if self._only_arguments or arg == "-" or not arg.startswith("-"):
            self._arguments.append(arg)
        elif arg == "--":
            self._only_arguments = True
        elif (option := self._flag_options.get(arg)) is not None:
            self._matched_options.append(MatchedOption(name=arg, value="", option=option))
        elif (option := self._value_options.get(arg)) is not None:
            self._pending_option = PendingOption(name=arg, option=option)
            self._state = ArgumentStateMachine.State.OPTION_VALUE_EXPECTED
        elif (matched_option := self._match_with_value(arg)) is not None:
            self._matched_options.append(matched_option)
        else:
            self._unknown_options.append(arg)

    def _match_with_value(self, arg: str) -> MatchedOption | None:
        if arg.startswith("--"):
            name, sep, value = arg.partition("=")
            if sep and (option := self._value_options.get(name)) is not None:
                return MatchedOption(name=name, value=value, option=option)
            return None

        for name in self._short_value_names:
            if arg.startswith(name) and len(arg) > len(name):
                return MatchedOption(name=name, value=arg[len(name):], option=self._value_options[name])
        return None
