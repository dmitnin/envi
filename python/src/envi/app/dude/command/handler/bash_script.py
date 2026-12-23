from envi.app.dude.command.handler.base import CommandHandler
from envi.paths import BASH_DIR
import envi.args as ap

import subprocess
from types import SimpleNamespace
from typing import override


class CommandHandlerBashScript(CommandHandler):
    """
    Runs a bash script from envi's bash/ directory. The script takes no
    arguments: the command only has --help, from the script's description.
    """

    def __init__(self, script_name: str, details: str | None = None):
        """script_name is e.g. "setup_ru_keyboard.sh"; details go into help after the description."""
        self._script_path = BASH_DIR / script_name
        self._details = details

    @property
    def script_path(self) -> str:
        return str(self._script_path)

    @override
    def build_argument_parser(self, program: str, desc: str) -> ap.ArgumentParser:
        return ap.ArgumentParser(
            program   = program,
            desc      = f"{desc}." + (f"\n\n{self._details}" if self._details else ""),
            arguments = [],
            options   = [],
        )

    @override
    def run(self, args: SimpleNamespace) -> int:
        return subprocess.run(["bash", self.script_path]).returncode
