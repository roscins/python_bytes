"""Tests for a game of ten worlds: the order of the levels and the map."""

import re
import unittest
from pathlib import Path

from engine.level_pack import map_order
from render.world_map import WORLD_NAMES, load_map_art, map_screen

ESCAPE_CODE = re.compile(r"\x1b\[[0-9;]*m")


class TenWorldsTest(unittest.TestCase):
    """World 10 comes last, and every world's map fits the window."""

    def test_world_ten_comes_after_world_nine(self):
        """Worlds are ordered by number, not by name."""
        paths = [Path(f"levels/w{world}/1-x/level.toml") for world in (10, 2, 9, 1)]
        worlds = [path.parts[1] for path in sorted(paths, key=map_order)]
        self.assertEqual(worlds, ["w1", "w2", "w9", "w10"])

    def test_every_map_fits_80_columns(self):
        """Five levels and a boss fit, also with two-digit ids."""
        art = load_map_art()
        for world in WORLD_NAMES:
            ids = [f"{world}-{number}" for number in range(1, 6)] + [f"boss-{world}"]
            for line in map_screen(world, ids, 5, art).split("\n"):
                self.assertLessEqual(len(ESCAPE_CODE.sub("", line)), 80, (world, line))
