from envi.args.argument_type import ArgumentType
from envi.type.undefined import Undefined

from collections.abc import Callable
from typing import Any


class ArgumentDesc:
    """
    A positional argument. Its value is found under name.lower(), e.g. args.file_path for FILE_PATH.

    Without a default it's required. A default is a value as typed on the command
    line, cast like one; None stays None. A multiple argument takes all the
    remaining positional arguments as a list. With a matcher, the argument
    takes only the words the matcher accepts, wherever they stand.
    """

    def __init__(self,
                 name: str,
                 type_: ArgumentType,
                 default: Any = Undefined,
                 matcher: Callable[[str], bool] | None = None,
                 multiple: bool = False,
                 desc: str | None = None):
        self._name = name
        self._type = type_
        self._default = default
        self._matcher = matcher
        self._multiple = multiple
        self._desc = desc

    @property
    def name(self) -> str:
        return self._name

    @property
    def type(self) -> ArgumentType:
        return self._type

    @property
    def default(self) -> Any:
        return self._default

    @property
    def required(self) -> bool:
        return self._default is Undefined

    @property
    def multiple(self) -> bool:
        return self._multiple

    @property
    def desc(self) -> str | None:
        return self._desc

    def accepts(self, arg: str) -> bool:
        return self._matcher is None or self._matcher(arg)

    def to_key(self) -> str:
        return self._name.lower()

    def cast(self, value: str | None) -> Any:
        if value is None:
            return None
        try:
            return self._type.cast(value)
        except ValueError as e:
            raise ValueError(f"Invalid {self._name} {value!r}: {e}") from None
