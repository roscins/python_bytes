"""A blank whose answer starts with ":" can be typed in the line modes."""

import unittest
from pathlib import Path

from engine.commands import handle_line
from engine.game_state import GameState
from engine.level_pack import load_levels

LEVELS_FOLDER = Path(__file__).parent.parent / "levels"


class ColonBlankTest(unittest.TestCase):
    """Level 3-4, wave 1: one of the blanks is a slice, ":"."""

    def setUp(self):
        """Open the wave."""
        self.state = GameState(load_levels(LEVELS_FOLDER))
        self.level = self.state.find_level("3-4")
        self.state.current_level = "3-4"
        self.state.current_wave = 1
        self.state.coding = True
        self.addCleanup(self.state.close)

    def test_colon_fills_the_blank(self):
        """":" is an answer, not an empty command."""
        for line in ["copy", ":", "is"]:
            handle_line(self.state, line)
        self.assertEqual(self.state.wave_text(self.level, 1).strip(),
                         self.level.waves[0].reference.strip())

    def test_commands_still_work_at_a_blank(self):
        """A colon followed by a word is still a command."""
        handle_line(self.state, ":clear")
        self.assertEqual(self.state.wave_text(self.level, 1), "")

    def test_command_with_a_space_after_the_colon(self):
        """": clear" is a command too."""
        handle_line(self.state, ": clear")
        self.assertEqual(self.state.wave_text(self.level, 1), "")


if __name__ == "__main__":
    unittest.main()
