"""Tests for the per-world map tilesets in art/."""

import unittest
from pathlib import Path

from render.palette import load_palette
from render.sprite import load_sprite
from render.world_map import PATH_THICKNESS, PATH_TOP, WORLD_NAMES

ART_FOLDER = Path(__file__).parent.parent / "art"

# Gold means reward, red means danger and cyan means Snek (art style guide).
RESERVED_CODES = {"6", "a", "c"}
OUTLINE_CODE = "2"
def tile(name):
    """Return the rows of the tile art/<name>.txt."""
    palette = load_palette(ART_FOLDER / "palette.txt")
    return load_sprite(ART_FOLDER / (name + ".txt"), palette)


def shape(rows):
    """Return the tile as it looks without colour: filled or empty pixels."""
    pixels = []
    for row in rows:
        pixels.append("".join("." if code == "." else "#" for code in row))
    return tuple(pixels)


class TestTilesets(unittest.TestCase):
    """Every world has an open node, a locked node and a path tile."""

    def test_tiles_are_8_by_8_with_few_unreserved_colours(self):
        """Each tile has the guide's size and colours."""
        for world in WORLD_NAMES:
            for name in (f"node-w{world}-open", f"node-w{world}-locked", f"path-w{world}"):
                with self.subTest(tile=name):
                    rows = tile(name)
                    self.assertEqual(len(rows), 8)
                    self.assertEqual({len(row) for row in rows}, {8})
                    codes = set("".join(rows)) - {"."}
                    self.assertFalse(codes & RESERVED_CODES)
                    self.assertLessEqual(len(codes - {OUTLINE_CODE}), 4)

    def test_nodes_differ_by_shape_alone(self):
        """No two worlds' nodes look the same without colour."""
        for state in ("open", "locked"):
            with self.subTest(state=state):
                shapes = {shape(tile(f"node-w{world}-{state}")) for world in WORLD_NAMES}
                self.assertEqual(len(shapes), len(WORLD_NAMES))

    def test_locked_nodes_show_a_padlock(self):
        """Every locked node has the same padlock above its world's floor."""
        for world in WORLD_NAMES:
            with self.subTest(world=world):
                rows = tile(f"node-w{world}-locked")
                self.assertEqual(rows[0], "..2222..")
                self.assertEqual(rows[5], ".222222.")

    def test_paths_fill_only_the_path_rows(self):
        """A path tile joins its neighbours on the rows the map draws the path."""
        for world in WORLD_NAMES:
            with self.subTest(world=world):
                for number, row in enumerate(tile(f"path-w{world}")):
                    if PATH_TOP <= number < PATH_TOP + PATH_THICKNESS:
                        self.assertNotIn(".", row)
                    else:
                        self.assertEqual(row, "." * 8)


if __name__ == "__main__":
    unittest.main()
