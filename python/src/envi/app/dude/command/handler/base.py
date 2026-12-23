import envi.args as ap

from abc import ABC, abstractmethod
from types import SimpleNamespace


class CommandHandler(ABC):
    """
    What a dude command does, see envi.app.dude.command.command.Command. It
    parses and completes the command's ARGS with its own
    envi.args.ArgumentParser.
    """

    @abstractmethod
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        """
        The parser for the words after the command's name. program is e.g.
        "dude GROUP NAME", desc the command's one-line description.
        """

    @abstractmethod
    def run(self, args: SimpleNamespace) -> int:
        """
        Run with the parsed arguments and return the exit code.
        """
