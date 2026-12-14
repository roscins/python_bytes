"""Samples, SampleIterator and take_slice()."""
from itertools import count, islice


class SampleIterator:
    """One pass over a list of samples."""

    def __init__(self, values):
        """Start before the first value."""
        self.values = values
        self.position = 0

    def __next__(self):
        """Return the next value, or raise StopIteration."""
        if self.position >= len(self.values):
            raise StopIteration
        value = self.values[self.position]
        self.position += 1
        return value

    def __iter__(self):
        """An iterator is its own iterator."""
        return self


class Samples:
    """An iterable of samples that can be looped over many times."""

    def __init__(self, values):
        """Keep the list of values."""
        self.values = values

    def __iter__(self):
        """Return a new iterator."""
        return SampleIterator(self.values)


def take_slice(start, stop):
    """Return the items start to stop of the stream 100, 105, ..."""
    # count() never ends, so islice() cuts out the part we want
    return list(islice(count(100, 5), start, stop))
