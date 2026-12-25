"""Tests for accessible mode."""

import unittest

from engine.__main__ import LEVELS_FOLDER, parse_arguments
from engine.boss import BossFight
from engine.game_state import GameState
from engine.level_pack import load_levels


class AccessibleTest(unittest.TestCase):
    """No time pressure."""

    def test_flag(self):
        """The command line knows the flag."""
        self.assertTrue(parse_arguments(["--accessible"]).accessible)

    def test_no_time_limits(self):
        """Neither a wave nor a boss runs out of time."""
        state = GameState(load_levels(LEVELS_FOLDER))
        state.accessible = True
        level = state.levels[0]
        level.waves[0].timer = 30
        self.assertIsNone(state.timer_for(level, 1))
        boss = next(level for level in state.levels if level.boss)
        fight = BossFight(boss, clock=iter([0, 10 ** 6]).__next__, untimed=True)
        self.assertFalse(fight.time_is_up())
