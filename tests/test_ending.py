"""Tests for the ending."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.commands import handle_line
from engine.ending import FINAL_BOSS
from engine.game_state import GameState
from engine.level_pack import load_levels
from render.ansi import strip_ansi
from tests.test_wave_screen import make_screen


class EndingTest(unittest.TestCase):
    """The credits wait for the last boss."""

    def test_credits_after_the_last_boss(self):
        """Before the win there is no ending; after it there is."""
        state = GameState(load_levels(LEVELS_FOLDER))
        self.assertIn("when the last boss", handle_line(state, "credits"))
        state.cleared = [FINAL_BOSS]
        self.assertIn("THE FACTORY IS AWAKE", handle_line(state, "credits"))

    def test_the_full_screen_shows_all_of_the_ending(self):
        """After the last boss, the ending and the credits get pages of their own."""
        screen, state, terminal, keyboard = make_screen(FINAL_BOSS, keys=["enter"] * 3)
        state.buffers = {FINAL_BOSS: {1: dict(screen.wave().reference)}}
        screen.load_editor()
        screen.submit()
        self.assertEqual(state.cleared, [FINAL_BOSS])
        self.assertEqual(keyboard.keys, [])
        shown = strip_ansi(terminal.text())
        for text in ("THE FACTORY IS AWAKE", "YOU WROTE EVERY LINE", "Thank you for playing"):
            self.assertIn(text, shown)
