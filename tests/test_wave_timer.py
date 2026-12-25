"""Tests for waves with a countdown."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.code_mode import start_coding
from engine.commands import do_submit
from engine.game_state import GameState
from engine.level_pack import LevelError, get_timer, load_levels
from engine.wave_timer import WaveTimer
from render.hud import HudInfo, second_line


class WaveTimerTest(unittest.TestCase):
    """The countdown, its level key and its place in the HUD."""

    def test_counts_down_to_zero(self):
        """The time left never goes below zero."""
        now = [100.0]
        timer = WaveTimer(("1-1", 1), 30, lambda: now[0])
        now[0] = 110.0
        self.assertEqual(timer.time_left(), 20)
        self.assertFalse(timer.time_is_up())
        now[0] = 200.0
        self.assertEqual(timer.time_left(), 0)
        self.assertTrue(timer.time_is_up())

    def test_level_key(self):
        """timer is optional, at least 10 seconds, and not for a boss."""
        self.assertIsNone(get_timer({}, "here", False))
        self.assertEqual(get_timer({"timer": 60}, "here", False), 60)
        for table, boss in (({"timer": 5}, False), ({"timer": 60}, True)):
            with self.assertRaises(LevelError):
                get_timer(table, "here", boss)

    def test_hud_shows_minutes_and_seconds(self):
        """The second HUD line shows the time left."""
        info = HudInfo(1, "Boot Sector", "1-1", "Hello", 0, 18, 10, 0, None, False, 65.4)
        self.assertIn("TIME 1:05", second_line(info, 80, False))


class TimedSubmitTest(unittest.TestCase):
    """Line mode: a submit after the time is up starts the wave again."""

    def test_late_submit_is_not_graded(self):
        """The starter comes back and no attempt is counted."""
        state = GameState(load_levels(LEVELS_FOLDER))
        level = state.find_level("1-1")
        level.waves[0].timer = 60
        start_coding(state, level)
        state.timer_for(level, state.current_wave)
        state.wave_timer.started_at -= 61
        answer = do_submit(state, [])
        self.assertIn("Time is up", answer)
        self.assertEqual(state.progress_for(level).wave_attempts[0], 0)
        self.assertFalse(state.wave_timer.time_is_up())
