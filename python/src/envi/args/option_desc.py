from envi.args.argument_type import ArgumentType
from envi.type.undefined import Undefined

import re
from typing import Any


_OPTION_SHORT_NAME = "-[A-Za-z0-9][A-Za-z0-9]*"
_OPTION_LONG_NAME = "--[A-Za-z0-9][A-Za-z0-9_-]*"

_PATTERN_OPTION_NAME = re.compile(fr"^(?:({_OPTION_SHORT_NAME}),)?({_OPTION_LONG_NAME})$")


class OptionDesc:
    """
    An option, named "-s,--long" or "--long". Its value is found under the long
    name, e.g. args.dry_run for --dry-run.

    A flag is False unless given. Any other option without a default is
    required. A default is a value as typed on the command line, cast like one;
    None stays None. A multiple option may be given more than once and its
    value is a list.
    """

    def __init__(self,
                 name: str,
                 type_: ArgumentType,
                 default: Any = Undefined,
                 multiple: bool = False,
                 desc: str | None = None):

        match = _PATTERN_OPTION_NAME.match(name)
        if not match:
            raise ValueError(f"Malformed option name {name!r}: expected '-s,--long' or '--long'")

        self._short_name: str | None = match.group(1)
        self._long_name: str = match.group(2)
        self._type = type_
        self._default = default
        self._multiple = multiple
        self._desc = desc

        if self.is_flag() and self._multiple:
            raise ValueError(f"Option {name!r} is both a flag and multiple")

    @property
    def short_name(self) -> str | None:
        return self._short_name

    @property
    def long_name(self) -> str:
        return self._long_name

    @property
    def names(self) -> list[str]:
        return [self._short_name, self._long_name] if self._short_name is not None else [self._long_name]

    @property
    def type(self) -> ArgumentType:
        return self._type

    def is_flag(self) -> bool:
        return self._type.is_flag()

    @property
    def default(self) -> Any:
        return self._default

    @property
    def multiple(self) -> bool:
        return self._multiple

    @property
    def desc(self) -> str | None:
        return self._desc

    def to_key(self) -> str:
        return self._long_name.lstrip("-").replace("-", "_")

    def cast(self, value: str | None, name: str | None = None) -> Any:
        """
        name is the option's name as given, for the error message.
        """
        if value is None:
            return None
        try:
            return self._type.cast(value)
        except ValueError as e:
            raise ValueError(f"Invalid value of {name or self._long_name} {value!r}: {e}") from None
