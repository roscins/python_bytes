"""The map draws each world's own tiles."""

import unittest

from render.world_map import load_map_art, map_frame


class TestWorldTiles(unittest.TestCase):
    """load_map_art and map_frame with a world number."""

    def test_every_world_has_its_own_tiles(self):
        """Ten worlds, ten different maps of the same levels."""
        frames = set()
        for world in range(1, 11):
            art = load_map_art(world=world)
            self.assertIsNotNone(art.path)
            frames.add(map_frame(1, ["1-1", "1-2"], None, art))
        self.assertEqual(len(frames), 10)

    def test_without_a_world_the_common_tiles_are_used(self):
        """The fallback has a plain path."""
        self.assertIsNone(load_map_art().path)


if __name__ == "__main__":
    unittest.main()
