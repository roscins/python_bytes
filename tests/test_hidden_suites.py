"""Tests for the test suites the player cannot see."""

import tempfile
import unittest
from pathlib import Path

from engine.level_pack import LevelError, get_tests
from grader.checks import run_check

SUITE = '''import unittest


class AddTest(unittest.TestCase):
    """Sums."""

    def test_small(self):
        """Small numbers add up."""
        from main import add

        self.assertEqual(add(1, 2), 3)

    def test_negative(self):
        """Negative numbers add up."""
        from main import add

        self.assertEqual(add(-1, -2), -3)
'''


class HiddenSuiteTest(unittest.TestCase):
    """A suite in tests/ grades the wave, one check per test method."""

    def load(self, suite):
        """Return the tests of a level folder that holds `suite`."""
        with tempfile.TemporaryDirectory() as folder:
            tests_folder = Path(folder) / "tests"
            tests_folder.mkdir()
            (tests_folder / "test_add.py").write_text(suite, encoding="utf-8")
            return get_tests({"test": [{"hidden": "test_add.py"}]}, "here", Path(folder))

    def test_one_named_check_per_method(self):
        """Each check is named by the method's docstring."""
        results = [run_check(test, "def add(a, b):\n    return abs(a) + abs(b)\n")
                   for test in self.load(SUITE)]
        self.assertEqual([result.name for result in results],
                         ["Small numbers add up.", "Negative numbers add up."])
        self.assertEqual([result.passed for result in results], [True, False])
        self.assertIn("AssertionError", results[1].message)

    def test_the_message_names_an_exception_the_player_made(self):
        """Not only names that end in Error, and never just "FAILED (errors=1)"."""
        test = self.load(SUITE)[0]
        for name in ("BatteryError", "JamFault"):
            code = f"class {name}(Exception):\n    pass\ndef add(a, b):\n    raise {name}('empty')\n"
            with self.subTest(name=name):
                self.assertEqual(run_check(test, code).message, f"main.{name}: empty")

    def test_docstring_is_required(self):
        """A method without a docstring would have no friendly name."""
        with self.assertRaises(LevelError):
            self.load(SUITE.replace('        """Small numbers add up."""\n', ""))
