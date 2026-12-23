from envi.app.git_console.command.base import Command
from envi.app.git_console.command.edit import CommandEdit
from envi.app.git_console.command.git_add import CommandGitAdd
from envi.app.git_console.command.git_amend import CommandGitAmend
from envi.app.git_console.command.git_commit import CommandGitCommit
from envi.app.git_console.command.git_diff import CommandGitDiff
from envi.app.git_console.command.git_log import CommandGitLog
from envi.app.git_console.command.git_pull import CommandGitPull
from envi.app.git_console.command.git_push import CommandGitPush
from envi.app.git_console.command.git_reset import CommandGitReset
from envi.app.git_console.command.git_revert import CommandGitRevert
from envi.app.git_console.command.git_show import CommandGitShow
from envi.app.git_console.command.help import CommandHelp
from envi.app.git_console.command.interactive import CommandInteractive
from envi.app.git_console.command.select import CommandSelect
from envi.app.git_console.command.skip import CommandSkip


COMMANDS: dict[str, Command] = {
    "select": CommandSelect(),
    "a":      CommandGitAdd(),
    "add":    CommandGitAdd(),
    "r":      CommandGitReset(),
    "reset":  CommandGitReset(),
    "revert": CommandGitRevert(),
    "d":      CommandGitDiff(staged=False),
    "D":      CommandGitDiff(staged=True),
    "e":      CommandEdit(),
    "s":      CommandSkip(),
    "skip":   CommandSkip(),
    "i":      CommandInteractive(with_untracked=False),
    "I":      CommandInteractive(with_untracked=True),
    "log":    CommandGitLog(),
    "show":   CommandGitShow(),
    "c":      CommandGitCommit(),
    "commit": CommandGitCommit(),
    "amend":  CommandGitAmend(),
    "push":   CommandGitPush(),
    "pull":   CommandGitPull(),
    "h":      CommandHelp(),
    "help":   CommandHelp(),
    # TODO: Show all staged diffs in succinct format
    # "dd": CommandGitDiffAll(),
}
