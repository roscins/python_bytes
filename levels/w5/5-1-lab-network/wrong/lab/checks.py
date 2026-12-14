"""Judge one reading."""


def is_warning(value, limit):
    """Return True if value is above limit."""
    # The limit itself is still fine
    return value > limit
