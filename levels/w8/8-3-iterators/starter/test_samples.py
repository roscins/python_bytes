"""Tests for Samples, SampleIterator and take_slice()."""
import unittest

from main import Samples, take_slice


class SamplesTest(unittest.TestCase):
    """Checks the iterable, its iterator and the stream slices."""

    def test_two_passes(self):
        """Every loop starts at the beginning."""
        samples = Samples([3, 1, 4])
        self.assertEqual(list(samples), [3, 1, 4])
        self.assertEqual(list(samples), [3, 1, 4])

    def test_separate_iterators(self):
        """Each call of iter() gives a new SampleIterator."""
        samples = Samples([8, 6])
        first = iter(samples)
        second = iter(samples)
        self.assertEqual(type(first).__name__, "SampleIterator")
        self.assertIsNot(first, second)
        self.assertEqual(next(first), 8)
        self.assertEqual(next(second), 8)
        self.assertEqual(next(first), 6)

    def test_iterator_returns_itself(self):
        """iter() of an iterator is that same iterator."""
        iterator = iter(Samples([5]))
        self.assertIs(iter(iterator), iterator)

    def test_exhaustion(self):
        """A used-up iterator stays used up."""
        iterator = iter(Samples([2]))
        next(iterator)
        for attempt in range(2):
            with self.assertRaises(StopIteration):
                next(iterator)
        self.assertEqual(list(Samples([])), [])

    def test_list_unchanged(self):
        """Reading the samples does not change the list."""
        values = [9, 0, 9]
        self.assertEqual(list(Samples(values)), [9, 0, 9])
        self.assertEqual(values, [9, 0, 9])

    def test_slices(self):
        """Slices of the endless stream 100, 105, 110, ..."""
        self.assertEqual(take_slice(0, 3), [100, 105, 110])
        self.assertEqual(take_slice(4, 6), [120, 125])
        self.assertEqual(take_slice(1000, 1001), [5100])
        self.assertEqual(take_slice(2, 2), [])


if __name__ == "__main__":
    unittest.main()
