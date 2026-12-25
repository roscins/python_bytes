"""The repaired line controller."""
from legacy.text import normalise_output

MAX_TEMPERATURE = 87


def average(values):
    """Return the mean, or 0.0 for no values."""
    if len(values) == 0:
        return 0.0
    return sum(values) / len(values)


def is_hot(value):
    """Return True above the limit."""
    return value >= MAX_TEMPERATURE


def alarms(readings):
    """Return the hot readings."""
    return [value for value in readings if is_hot(value)]


def summary(readings):
    """Return the report line."""
    return f"n={len(readings)} avg={average(readings):.1f} hot={len(alarms(readings))}"


def matches(expected, printed):
    """Compare two outputs as the game does."""
    return normalise_output(expected) == normalise_output(printed)
