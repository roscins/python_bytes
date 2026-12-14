"""Tests for the robot package. Read them: the robot must do this."""
import contextlib
import importlib
import io
import sys
import unittest


class RobotTest(unittest.TestCase):
    """Check the promises that a printed mission does not show."""

    def test_import_is_silent(self):
        """A main guard keeps main.py quiet when another file imports it."""
        sys.modules.pop("main", None)
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen):
            importlib.import_module("main")
        self.assertEqual(screen.getvalue(), "", "importing main.py printed something")

    def test_empty_queue(self):
        """An empty queue gives None."""
        from robot.parts import CommandQueue

        self.assertIsNone(CommandQueue().take())

    def test_equal_positions(self):
        """Equal positions are equal and print as (x, y)."""
        from robot.parts import Vector2D

        self.assertEqual(Vector2D(1, 2), Vector2D(1, 2))
        self.assertNotEqual(Vector2D(1, 2), Vector2D(2, 1))
        self.assertEqual(str(Vector2D(1, 2)), "(1, 2)")

    def test_bad_charge(self):
        """A robot cannot be built with 150 percent."""
        from robot.core import Robot

        with self.assertRaises(ValueError):
            Robot("Bolt", 150)


if __name__ == "__main__":
    unittest.main()
