"""Tests for route pictures."""

import unittest

from engine.level_pack import LevelError, get_grid
from render.ansi import visible_length
from render.grid_path import path_lines


class GridPathTest(unittest.TestCase):
    """Drawing and checking a grid."""

    def test_plain_picture(self):
        """The path is marked; start and goal keep their letters."""
        lines = path_lines(["S.#", "..G"], [[0, 0], [1, 0], [1, 1], [1, 2]], False)
        self.assertEqual(lines, ["    S . #", "    * * G"])

    def test_colour_cells_are_two_wide(self):
        """A row of three cells takes six columns after the indent."""
        self.assertEqual(visible_length(path_lines(["S.G"], [], True)[0]), 10)

    def test_path_through_a_wall_is_refused(self):
        """A level mistake is found when it is loaded."""
        with self.assertRaises(LevelError):
            get_grid({"grid": ["S#G"], "path": [[0, 1]]}, "here")
