"""Tests for the Codex."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.game_state import GameState
from engine.level_pack import load_levels
from engine.loop import handle_line


class CodexTest(unittest.TestCase):
    """Only cleared levels are listed, and words are searched."""

    def test_fills_as_levels_are_cleared(self):
        """Empty at first, then searchable."""
        state = GameState(load_levels(LEVELS_FOLDER))
        self.assertIn("empty", handle_line(state, "codex"))
        state.cleared = ["1-1"]
        self.assertIn("1-1", handle_line(state, "codex"))
        self.assertIn("print", handle_line(state, "codex print"))
        self.assertIn("Nothing", handle_line(state, "codex heapq"))
