"""Sensor records and the reading log."""

from collections import namedtuple

Reading = namedtuple("Reading", ["sensor", "tick", "value"])


def parse_line(line):
    """Turn "sensor,tick,value" into a Reading, or raise ValueError."""
    sensor, tick, value = line.strip().split(",")
    if sensor == "":
        raise ValueError("no sensor name")
    return Reading(sensor, int(tick), int(value))


class ReadingLog:
    """A read-only sequence of readings."""

    def __init__(self, readings=()):
        """Keep a private copy of the readings."""
        self._readings = list(readings)

    def __len__(self):
        """Return how many readings there are."""
        return len(self._readings)

    def __getitem__(self, index):
        """Return one reading, or a new log for a slice."""
        if isinstance(index, slice):
            return ReadingLog(self._readings[index])
        return self._readings[index]
