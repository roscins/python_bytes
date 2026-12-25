"""Boss 10: tests the player does not see."""
import unittest


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_start_is_ignored_in_fault(self):
        """A faulty line does not start."""
        from factory.core import run_states

        self.assertEqual(run_states(["start", "fault", "start"])[-1], "FAULT")

    def test_control(self):
        """The speed closes half the gap each step."""
        from factory.core import control

        self.assertEqual(control(0.0, 8.0, 0.5, 3), 7.0)

    def test_round_the_wall(self):
        """The path goes around."""
        from factory.core import shortest_path

        self.assertEqual(shortest_path(["S#G", "..."]), 4)

    def test_each_job_once(self):
        """A job is not repeated to fill the shift."""
        from factory.core import best_value

        self.assertEqual(best_value([[2, 3]], 8), 3)
