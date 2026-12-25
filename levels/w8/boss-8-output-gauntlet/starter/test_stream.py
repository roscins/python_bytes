"""Part of what the pipeline is checked against. Read-only."""

import itertools
import unittest

import main
from stream.pipeline import batches, merge, over_limit, parse_stream
from stream.records import Reading, ReadingLog, parse_line


def endless_lines():
    """Yield sensor lines for ever."""
    for tick in itertools.count():
        yield f"temp,{tick},{tick}"


class StreamTest(unittest.TestCase):
    """Checks records, the log and the generators."""

    def test_parse_line(self):
        reading = parse_line(" temp,4,-3\n")
        self.assertEqual(reading, Reading("temp", 4, -3))
        self.assertEqual(reading._fields, ("sensor", "tick", "value"))

    def test_bad_lines(self):
        for line in ["", "temp,1", "temp,1,2,3", ",1,2", "temp,x,2", "temp,1,y"]:
            with self.assertRaises(ValueError):
                parse_line(line)

    def test_log_is_a_sequence(self):
        source = [Reading("a", tick, tick) for tick in range(5)]
        log = ReadingLog(source)
        source.append(Reading("a", 9, 9))
        self.assertEqual(len(log), 5)
        self.assertEqual(log[-1].tick, 4)
        self.assertIsInstance(log[1:3], ReadingLog)
        self.assertEqual([r.tick for r in log[::-2]], [4, 2, 0])
        self.assertEqual([r.tick for r in log], [0, 1, 2, 3, 4])
        self.assertEqual(len(ReadingLog()), 0)
        with self.assertRaises(IndexError):
            log[5]

    def test_stream_is_lazy(self):
        found = over_limit(parse_stream(endless_lines()), 2)
        self.assertEqual([next(found).value, next(found).value], [3, 4])

    def test_merge_is_lazy(self):
        merged = merge([1, 2], itertools.count(10))
        self.assertEqual(list(itertools.islice(merged, 4)), [1, 2, 10, 11])

    def test_batches_take_only_what_they_need(self):
        source = iter(range(10))
        groups = batches(source, 3)
        self.assertEqual(next(groups), [0, 1, 2])
        self.assertEqual(next(source), 3)
        self.assertEqual(list(groups), [[4, 5, 6], [7, 8, 9]])
        self.assertEqual(list(batches([1, 2, 3], 2)), [[1, 2], [3]])
        self.assertEqual(list(batches([], 2)), [])


if __name__ == "__main__":
    unittest.main()
