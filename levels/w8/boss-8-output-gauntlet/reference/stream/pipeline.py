"""Generators that process sensor readings."""

from stream.records import ReadingLog, parse_line


def parse_stream(lines):
    """Yield a Reading for each good line."""
    for line in lines:
        try:
            yield parse_line(line)
        except ValueError:
            pass


def merge(*sources):
    """Yield everything from each source in turn."""
    for source in sources:
        yield from source


def over_limit(readings, limit):
    """Yield the readings whose value is above the limit."""
    return (reading for reading in readings if reading.value > limit)


def batches(items, size):
    """Yield lists of `size` items; the last one may be shorter."""
    batch = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def jumps(lines):
    """Return [sensor, change] for each reading after a sensor's first."""
    last = {}
    changes = []
    for reading in parse_stream(lines):
        if reading.sensor in last:
            changes.append([reading.sensor, reading.value - last[reading.sensor]])
        last[reading.sensor] = reading.value
    return changes


def batch_values(lines, size):
    """Return the good values in groups of `size`."""
    values = (reading.value for reading in parse_stream(lines))
    return list(batches(values, size))


def log_window(lines, start, stop, step):
    """Return [length of a log slice, its ticks, its type name]."""
    part = ReadingLog(parse_stream(lines))[start:stop:step]
    return [len(part), [reading.tick for reading in part], type(part).__name__]
