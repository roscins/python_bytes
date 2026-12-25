"""The release zip holds the game, leaves the rest out, and starts."""

import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.build_release import build_zip, is_wanted
from tools.smoke_release import smoke_test


class TestReleaseZip(unittest.TestCase):
    """Build the real zip once and look inside it."""

    @classmethod
    def setUpClass(cls):
        """Build the zip in a temporary folder."""
        cls.folder = tempfile.TemporaryDirectory()
        cls.zip_path = build_zip(Path(cls.folder.name), "test")
        with zipfile.ZipFile(cls.zip_path) as release:
            cls.names = release.namelist()

    @classmethod
    def tearDownClass(cls):
        """Remove the temporary folder."""
        cls.folder.cleanup()

    def test_the_game_is_in_one_folder(self):
        """Every file is under the versioned folder, and the needed ones are there."""
        for name in self.names:
            self.assertTrue(name.startswith("python-bytes-test/"), name)
        for name in ["play.py", "LICENSE", "levels/concepts.toml", "levels/exam.toml",
                     "art/palette.txt", "runner/repl_worker.py"]:
            self.assertIn("python-bytes-test/" + name, self.names)

    def test_developer_files_are_left_out(self):
        """No tests, tools, workflows or caches."""
        for name in self.names:
            inside = name.split("/", 1)[1]
            self.assertFalse(inside.startswith(("tests/", "tools/", ".github/", "docs/design/")), name)
            self.assertNotIn("__pycache__", name)

    def test_the_unzipped_game_starts(self):
        """It starts, saves and quits in plain and accessible mode."""
        self.assertEqual(smoke_test(self.zip_path), [])

    def test_leftovers_are_not_wanted(self):
        """Caches and hidden files stay out."""
        self.assertFalse(is_wanted(Path("engine/__pycache__/loop.cpython-312.pyc")))
        self.assertFalse(is_wanted(Path("levels/.DS_Store")))
        self.assertTrue(is_wanted(Path("levels/exam.toml")))


if __name__ == "__main__":
    unittest.main()
