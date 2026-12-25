"""Boss 8: tests the player does not see."""
import itertools
import unittest


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_endless_source(self):
        """The pipeline is lazy, so an endless source is fine."""
        from stream.pipeline import batches, over_limit, parse_stream

        readings = parse_stream(itertools.repeat("temp,1,50"))
        first = next(iter(batches(over_limit(readings, 10), 2)))
        self.assertEqual([item.value for item in first], [50, 50])

    def test_bad_lines(self):
        """A wrong line raises ValueError."""
        from stream.records import parse_line

        for line in ("temp,4", ",1,2", "temp,x,2", "temp,1,2,3"):
            with self.assertRaises(ValueError):
                parse_line(line)

    def test_log_keeps_its_copy(self):
        """Changing the source list does not change the log."""
        from stream.records import ReadingLog, parse_line

        source = [parse_line("a,1,1")]
        log = ReadingLog(source)
        source.append(parse_line("a,2,2"))
        self.assertEqual(len(log), 1)
