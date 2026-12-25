"""Tests for the shop."""

import tempfile
import unittest
from pathlib import Path

from engine.__main__ import LEVELS_FOLDER
from engine.game_state import GameState
from engine.level_pack import load_levels
from engine.loop import handle_line
from engine.save_file import load_progress, save_progress
from render.world_map import load_map_art


class ShopTest(unittest.TestCase):
    """Buying, wearing and saving a colour."""

    def setUp(self):
        """Start a game with 40 coins."""
        self.levels = load_levels(LEVELS_FOLDER)
        self.state = GameState(self.levels)
        self.state.coins = 40

    def test_buy_and_keep(self):
        """A bought colour is worn and survives a save."""
        handle_line(self.state, "buy cyan")
        self.assertEqual((self.state.coins, self.state.skin), (10, "cyan"))
        with tempfile.TemporaryDirectory() as folder:
            save_progress(self.state, Path(folder) / "save.json")
            loaded = GameState(self.levels)
            load_progress(loaded, Path(folder) / "save.json")
        self.assertEqual((loaded.owned, loaded.skin), (["cyan"], "cyan"))

    def test_too_expensive(self):
        """Without the coins nothing changes."""
        self.assertIn("costs 80", handle_line(self.state, "buy gold"))
        self.assertEqual(self.state.coins, 40)

    def test_skin_recolours_snek(self):
        """The map art of a colour differs from the usual one."""
        self.assertNotEqual(load_map_art(skin="6").snek, load_map_art().snek)
