class UndefinedType:
    """
    The type of Undefined: a marker for "no value given" where None is a valid value.
    """

    def __repr__(self) -> str:
        return "Undefined"


Undefined = UndefinedType()
