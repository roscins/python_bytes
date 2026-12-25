"""Tests for legacy-code files: provided, and exempt from the construct rule."""

import unittest

from engine.level_pack import LevelError, Wave, get_exempt
from grader.progression import checked_files

PATHS = ["main.py", "lab/old.py", "test_lab.py"]


class LegacyCodeTest(unittest.TestCase):
    """Which files rule 1 reads."""

    def wave(self, exempt):
        """Return a project wave with a given old module."""
        return Wave("debug", "Fix it.", project=PATHS, readonly=["lab/old.py", "test_lab.py"],
                    exempt=exempt)

    def test_given_module_is_checked(self):
        """A read-only module follows the rule unless it is exempt; a test file never does."""
        self.assertEqual(checked_files(self.wave([]), "starter"), ["main.py", "lab/old.py"])
        self.assertEqual(checked_files(self.wave([]), "reference"), ["main.py"])

    def test_exempt_file_is_skipped(self):
        """A legacy file may use anything."""
        self.assertEqual(checked_files(self.wave(["lab/old.py"]), "starter"), ["main.py"])

    def test_exempt_must_be_a_project_file(self):
        """A typing mistake in exempt is an error."""
        with self.assertRaises(LevelError):
            get_exempt({"exempt": ["lab/gone.py"]}, PATHS, "here")
