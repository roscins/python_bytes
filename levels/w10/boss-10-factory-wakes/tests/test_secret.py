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

    def test_stop(self):
        """stop turns a running line off, and a line that is off has no faults."""
        from factory.core import run_states

        self.assertEqual(run_states(["fault", "start", "stop"]), ["OFF", "RUNNING", "OFF"])

    def test_rounds_only_the_answer(self):
        """The speed is rounded at the end, not in every step."""
        from factory.core import control

        self.assertEqual(control(0.0, 1.0, 0.15, 10), 0.8)

    def test_shortest_on_an_open_floor(self):
        """With many ways to the goal, the shortest one counts."""
        from factory.core import shortest_path

        self.assertEqual(shortest_path(["....", ".S..", "...G", "...."]), 3)

    def test_best_beats_greedy(self):
        """Taking the most valuable or the first job is not always best."""
        from factory.core import best_value

        jobs = [[3, 4], [4, 5], [2, 3]]
        self.assertEqual(best_value(jobs, 5), 7)
        self.assertEqual(best_value(jobs, 6), 8)


    def test_other_events_change_nothing(self):
        """stop does not clear a fault, and reset does not stop a running line."""
        from factory.core import run_states

        self.assertEqual(run_states(["start", "fault", "stop"])[-1], "FAULT")
        self.assertEqual(run_states(["start", "reset"])[-1], "RUNNING")
