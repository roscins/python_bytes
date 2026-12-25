"""Tests for the factory. Read them: it must do this."""
import unittest


class FactoryTest(unittest.TestCase):
    """The promises the brief makes."""

    def test_reset(self):
        """A fault is cleared by reset."""
        from factory.core import run_states

        self.assertEqual(run_states(["start", "fault", "reset"]), ["RUNNING", "FAULT", "OFF"])

    def test_wall(self):
        """A walled-in goal gives -1."""
        from factory.core import shortest_path

        self.assertEqual(shortest_path(["S#G"]), -1)
