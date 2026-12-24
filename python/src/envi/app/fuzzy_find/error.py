class FuzzyFindError(Exception):
    """
    A user's error, e.g. wrong arguments: printed without a traceback.
    """


class FuzzyFindArgumentError(FuzzyFindError):
    """
    Wrong arguments of a command: printed with the command's usage.
    """
