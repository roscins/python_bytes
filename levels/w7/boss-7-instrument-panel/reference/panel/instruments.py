"""Closures: counters, odometers and scalers."""


def make_counter():
    """Return a function that counts its own calls."""
    count = 0

    def tick():
        """Count one more call."""
        nonlocal count
        count += 1
        return count

    return tick


def make_odometer(start=0):
    """Return a function that adds steps to a running total."""
    total = start

    def add(*steps):
        """Add every step and return the total."""
        nonlocal total
        total += sum(steps)
        return total

    return add


def make_scaler(factor):
    """Return a function that multiplies by factor."""

    def scale(value):
        """Multiply value by the remembered factor."""
        return value * factor

    return scale


def make_scalers(factors):
    """Return one scaler for each factor."""
    return [make_scaler(factor) for factor in factors]


def counter_run(names):
    """Keep one counter per name and return every count."""
    counters = {}
    counts = []
    for name in names:
        if name not in counters:
            counters[name] = make_counter()
        counts.append(counters[name]())
    return counts


def odometer_run(start, batches):
    """Feed each batch to one odometer and return the totals."""
    add = make_odometer(start)
    return [add(*batch) for batch in batches]


def scale_all(factors, value):
    """Return value scaled by every factor."""
    return [scale(value) for scale in make_scalers(factors)]
