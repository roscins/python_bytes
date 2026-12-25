"""9-1: checks on the player's Job and shift."""
import unittest

import main


class ShiftTest(unittest.TestCase):
    """What the printed log cannot show."""

    def test_frozen(self):
        """A Job refuses changes, because it is frozen."""
        job = main.Job("weld", 30)
        with self.assertRaises(AttributeError):
            job.minutes = 45

    def test_shift_marks_both_ends(self):
        """shift(log) writes start before the block and stop after it."""
        log = []
        with main.shift(log) as entries:
            self.assertEqual(log, ["start"])
            entries.append("cut")
        self.assertEqual(log, ["start", "cut", "stop"])
