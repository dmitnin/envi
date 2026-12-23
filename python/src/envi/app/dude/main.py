"""
dude: a Swiss Army knife of small, not so often used tools, run as
dude GROUP... COMMAND [ARGS...], e.g. dude term colors fg256.

Commands are grouped in a tree, see envi.app.dude.commands. Each command's
handler parses its ARGS with envi.args, so bash completes the groups' and
commands' names, then each command's options and arguments.
"""

from envi.app.dude.commands import DUDE
from envi.args.argument_parser import COMPLETE_OPTION

import sys


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    if argv[:1] == [COMPLETE_OPTION]:
        for completion in DUDE.complete(DUDE.name, argv[1:]):
            print(completion)
        return 0

    return DUDE.run(DUDE.name, argv)
