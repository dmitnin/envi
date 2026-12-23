from envi.app.dude.command.handler.base import CommandHandler

from dataclasses import dataclass


@dataclass(frozen=True)
class Command:
    """
    A command in dude's tree, see envi.app.dude.command.group:
        dude [GROUP...] NAME [ARGS...]
    Its handler parses ARGS and does the work.
    """

    name:    str
    desc:    str
    handler: CommandHandler

    def run(self, program: str, argv: list[str]) -> int:
        """
        Run with the words after the name; program is e.g. "dude GROUP NAME".
        """
        args = self.handler.build_argument_parser(program=program, desc=self.desc).parse_or_exit(argv)
        return self.handler.run(args)

    def complete(self, program: str, words: list[str]) -> list[str]:
        """
        Completions for the last of words, see envi.args.ArgumentParser.complete().
        """
        return self.handler.build_argument_parser(program=program, desc=self.desc).complete(words)
