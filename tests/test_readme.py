"""Checks that the README points at files that exist."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class ReadmeLinkTest(unittest.TestCase):
    """The README is the front page, so its links must work."""

    def test_local_links_exist(self):
        """Every link to a file in the repository finds that file."""
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if not target.startswith("http"):
                self.assertTrue((ROOT / target).exists(), target)


if __name__ == "__main__":
    unittest.main()
