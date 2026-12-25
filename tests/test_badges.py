"""Tests for badges."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.badges import badge_list
from engine.game_state import GameState
from engine.level_pack import load_levels


class BadgeTest(unittest.TestCase):
    """Badges follow from progress."""

    def earned(self, state):
        """Return the names of the earned badges."""
        return [name for name, _, done in badge_list(state) if done]

    def test_new_player_has_none(self):
        """Nothing is earned before playing."""
        self.assertEqual(self.earned(GameState(load_levels(LEVELS_FOLDER))), [])

    def test_world_without_hints(self):
        """Clearing World 1 unaided earns two badges; a hint removes one."""
        state = GameState(load_levels(LEVELS_FOLDER))
        state.cleared = [level.id for level in state.levels if level.world == 1]
        self.assertIn("No Hints", self.earned(state))
        state.progress_for(state.find_level("1-1")).hints_bought[0] = 1
        self.assertNotIn("No Hints", self.earned(state))
