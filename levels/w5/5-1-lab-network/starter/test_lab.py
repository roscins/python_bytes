"""Tests for the lab package. Read them: they are what the other machines expect."""
import contextlib
import importlib
import io
import sys
import unittest


class LabTest(unittest.TestCase):
    """Check each module, and that importing prints nothing."""

    def test_import_is_silent(self):
        """A main guard keeps main.py quiet when another file imports it."""
        for name in ["main", "lab.report", "lab.checks", "lab.maths", "lab"]:
            sys.modules.pop(name, None)
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen):
            main = importlib.import_module("main")
        self.assertEqual(screen.getvalue(), "", "importing main.py printed something")
        self.assertTrue(callable(getattr(main, "main", None)), "main.py needs main()")

    def test_is_warning(self):
        """Only a value above the limit is a warning."""
        from lab.checks import is_warning

        self.assertTrue(is_warning(11, 10))
        self.assertFalse(is_warning(10, 10))

    def test_total(self):
        """The total of no numbers is 0."""
        from lab.maths import total

        self.assertEqual(total([]), 0)
        self.assertEqual(total([1.5, 2]), 3.5)

    def test_build_report(self):
        """Warnings come first, then the excess and the skipped rows."""
        from lab.report import build_report

        rows = [["a", "7", "5"], ["b", "?", "5"]]
        self.assertEqual(build_report(rows), ["WARN a 7.0", "EXCESS 2.0", "SKIPPED 1"])


if __name__ == "__main__":
    unittest.main()
