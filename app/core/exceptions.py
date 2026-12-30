class InputError(ValueError):
    """Safe error message without source data."""


class InputTooLarge(InputError):
    pass


class UnsupportedFormat(InputError):
    pass
