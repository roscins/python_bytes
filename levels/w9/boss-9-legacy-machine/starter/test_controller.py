"""Tests for the controller. Read them: the machine must do this."""
import unittest


class ControllerTest(unittest.TestCase):
    """The promises the brief makes."""

    def test_average(self):
        """The mean of several values."""
        from legacy.controller import average

        self.assertEqual(average([1, 2, 3]), 2.0)

    def test_no_values(self):
        """No readings give 0.0."""
        from legacy.controller import average

        self.assertEqual(average([]), 0.0)
