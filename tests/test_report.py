"""Tests for the progress report."""

import tempfile
import unittest
from pathlib import Path

from engine.__main__ import LEVELS_FOLDER
from engine.game_state import GameState
from engine.level_pack import load_levels
from engine.loop import handle_line
from engine.report import REPORT_NAME, grade_for


class ReportTest(unittest.TestCase):
    """Grades and the written file."""

    def test_grade_limits(self):
        """Each grade starts at its own mark."""
        self.assertEqual([grade_for(score) for score in (100, 89, 88, 41, 40)],
                         ["A", "A", "B", "E", "F"])

    def test_report_is_saved(self):
        """The file holds both tiers."""
        with tempfile.TemporaryDirectory() as folder:
            state = GameState(load_levels(LEVELS_FOLDER), Path(folder))
            handle_line(state, "report")
            text = (Path(folder) / REPORT_NAME).read_text(encoding="utf-8")
        self.assertIn("Basic", text)
        self.assertIn("Advanced", text)
