"""Accessible mode has no time limits, and the boss screens must not claim one."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.boss_turns import current_screen
from engine.boss import BossFight
from engine.level_pack import load_levels
from engine.level_screen import boss_intro_text


class UntimedBossTest(unittest.TestCase):
    """The intro and the boss screen say there is no limit."""

    def test_no_time_is_announced(self):
        """Neither screen names minutes or counts down."""
        boss = next(level for level in load_levels(LEVELS_FOLDER) if level.boss)
        intro = boss_intro_text(boss, untimed=True)
        screen = current_screen(BossFight(boss, untimed=True), plain=True)
        self.assertIn("3 tries, no time limit.", intro)
        self.assertNotIn("minutes", intro.splitlines()[-1])
        self.assertIn("NO TIME LIMIT", screen)

    def test_timed_fight_still_shows_the_clock(self):
        """The ordinary plain mode keeps its countdown."""
        boss = next(level for level in load_levels(LEVELS_FOLDER) if level.boss)
        self.assertIn("TIME ", current_screen(BossFight(boss), plain=True))
