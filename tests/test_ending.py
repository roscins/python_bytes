"""Tests for the ending."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.commands import handle_line
from engine.ending import FINAL_BOSS
from engine.game_state import GameState
from engine.level_pack import load_levels


class EndingTest(unittest.TestCase):
    """The credits wait for the last boss."""

    def test_credits_after_the_last_boss(self):
        """Before the win there is no ending; after it there is."""
        state = GameState(load_levels(LEVELS_FOLDER))
        self.assertIn("when the last boss", handle_line(state, "credits"))
        state.cleared = [FINAL_BOSS]
        self.assertIn("THE FACTORY IS AWAKE", handle_line(state, "credits"))
