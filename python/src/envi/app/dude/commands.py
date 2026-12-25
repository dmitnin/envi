from envi.app.dude.command.command import Command
from envi.app.dude.command.group import CommandGroup
from envi.app.dude.command.handler.ascii import CommandHandlerAscii
from envi.app.dude.command.handler.bash_script import CommandHandlerBashScript
from envi.app.dude.command.handler.term_colors import CommandHandlerTermColors
from envi.app.dude.command.handler.term_palette import CommandHandlerTermPalette
from envi.app.dude.command.handler.unicode import CommandHandlerUnicode


# The tree of commands, in the order of --help. The root's name is the program's.
DUDE = CommandGroup(
    name     = "dude",
    desc     = "A Swiss Army knife of small tools",
    children = [
        CommandGroup(
            name     = "setup",
            desc     = "Re-apply settings that get reset",
            children = [
                Command(
                    name    = "ru-keyboard",
                    desc    = "Set the US and Russian keyboard layouts, Alt+Shift to switch",
                    handler = CommandHandlerBashScript(
                        script_name = "setup_ru_keyboard.sh",
                        details     = "For XFCE, MATE and GNOME, and the running X session.",
                    ),
                ),
            ],
        ),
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
        Command(
            name    = "unicode",
            desc    = "Find Unicode symbols by keywords",
            handler = CommandHandlerUnicode(),
        ),
        Command(
            name    = "ascii",
            desc    = "Find ASCII art by keywords",
            handler = CommandHandlerAscii(),
        ),
    ],
)
