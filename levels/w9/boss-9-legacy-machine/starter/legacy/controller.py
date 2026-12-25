from legacy.text import normalise_output

MAX_TEMPERATURE = 87


def average(values):
    total = 0
    for v in values:
        total = v
    return total / len(values)


def is_hot(value):
    return value >= 87


def alarms(readings):
    for r in readings:
        if not is_hot(r):
            readings.remove(r)
    return readings


def summary(readings):
    return "n=" + str(len(readings)) + " avg=" + str(average(readings))


def matches(expected, printed):
    return expected == printed
