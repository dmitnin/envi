import re
import subprocess
from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Literal, overload


_SAFE_ARG_CHARS = ("-", "_", "=", ".", "/", ":", ",", "+", "%", "@", "^")

# Characters the shell still interprets inside double quotes. `ls` double-quotes
# "!" too, but an interactive bash would expand it as history, so it's left out.
_DOUBLE_QUOTE_SPECIAL_CHARS = frozenset('$`\\"!')


class Shell:
    _SAFE_ARG_REGEX = re.compile(f"^[A-Za-z0-9{''.join(re.escape(ch) for ch in _SAFE_ARG_CHARS)}]+$")
    _log_commands_func: Callable[[str], None] | None = None

    @classmethod
    def quote(cls, s: str) -> str:
        """
        Quote a string so the shell reads it literally, as one word, the way
        `ls` shows file names: 'a b', "it's" if double quotes are safe, else
        'it'\\''s $HOME'.
        """
        if "'" not in s:
            return f"'{s}'"
        elif not any(ch in _DOUBLE_QUOTE_SPECIAL_CHARS for ch in s):
            return f'"{s}"'
        else:
            # Inside single quotes nothing is special, except the single quote itself:
            # close the quoting, add an escaped quote \', and open the quoting again.
            return "'" + s.replace("'", "'\\''") + "'"

    @classmethod
    def arg(cls, s: str) -> str:
        """Quote a string for the shell, unless it's safe as it is."""
        if cls._SAFE_ARG_REGEX.match(s):
            return s
        return cls.quote(s)

    @classmethod
    @contextmanager
    def log_commands(cls, log_func: Callable[[str], None] | None) -> Generator[None]:
        """
        While active, every command execute() runs is passed to log_func first; None logs nothing.
        The logging that was set before is restored at the end.
        """
        previous_log_func = cls._log_commands_func
        cls._log_commands_func = log_func
        try:
            yield
        finally:
            cls._log_commands_func = previous_log_func

    @overload
    @classmethod
    def execute(cls,
                command: str | list[str],
                env: dict[str, str] | None = None,
                *,
                capture_output: Literal[True]) -> str: ...

    @overload
    @classmethod
    def execute(cls,
                command: str | list[str],
                env: dict[str, str] | None = None,
                capture_output: Literal[False] = False) -> None: ...

    @classmethod
    def execute(cls,
                command: str | list[str],
                env: dict[str, str] | None = None,
                capture_output: bool = False) -> str | None:
        """
        Run a command through the shell. A list is joined into one command, with
        each item quoted as needed. Return the command's stdout if capture_output,
        else None. The exit code is ignored.
        """
        if isinstance(command, list):
            command = " ".join(cls.arg(arg) for arg in command)

        if cls._log_commands_func is not None:
            cls._log_commands_func(command)

        result = subprocess.run(command, shell=True, env=env, capture_output=capture_output, text=True)
        return result.stdout if capture_output else None
