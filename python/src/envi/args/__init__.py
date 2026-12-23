"""
Command-line parsing with bash completion, used as `import envi.args as ap`.
See ArgumentParser.
"""

from envi.args.argument_desc import ArgumentDesc
from envi.args.argument_parser import ArgumentError, ArgumentParser
from envi.args.argument_type import ArgumentType
from envi.args.option_desc import OptionDesc

__all__ = ["ArgumentDesc", "ArgumentError", "ArgumentParser", "ArgumentType", "OptionDesc"]
