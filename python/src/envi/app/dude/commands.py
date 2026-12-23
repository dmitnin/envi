from envi.app.dude.command.command import Command
from envi.app.dude.command.group import CommandGroup
from envi.app.dude.command.handler.term_colors import CommandHandlerTermColors
from envi.app.dude.command.handler.term_palette import CommandHandlerTermPalette


# The tree of commands, in the order of --help. The root's name is the program's.
DUDE = CommandGroup(
    name     = "dude",
    desc     = "A Swiss Army knife of small tools",
    children = [
        CommandGroup(
            name     = "term",
            desc     = "Terminal colors",
            children = [
                Command(
                    name    = "colors",
                    desc    = "Print the codes 0...255 in the terminal's colors",
                    handler = CommandHandlerTermColors(),
                ),
                Command(
                    name    = "palette",
                    desc    = "Compare icat's ANSI palette with the terminal's",
                    handler = CommandHandlerTermPalette(),
                ),
            ],
        ),
    ],
)
