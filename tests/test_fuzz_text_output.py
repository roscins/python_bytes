"""Failures the fuzzer found (tools/fuzz.py): escape codes and lines that are too wide."""

import unittest

from engine.loop import plain_writer
from render.ansi import visible_length
from render.panel import panel
from render.screen import size_problem, too_small_message
from tests.test_wave_screen import make_screen

SNAKES = "print('" + "\U0001F40D" * 100 + "')"


def plain(text):
    """Return what the plain mode writes for `text`."""
    written = []
    plain_writer(written.append)(text)
    return written[0]


class PlainModeTest(unittest.TestCase):
    """--plain writes no escape codes and no line past 80 columns."""

    def test_no_escape_codes(self):
        self.assertNotIn("\x1b", plain("  1 | \x1b[31mred"))

    def test_long_game_lines_are_wrapped(self):
        code = '  1 | stores = [("list", numbers), ("set", set(numbers)), ("dict", dict.fromkeys(numbers))]'
        for line in plain(code + "\n" + SNAKES).split("\n"):
            self.assertLessEqual(visible_length(line), 80)

    def test_short_lines_are_left_alone(self):
        self.assertEqual(plain("+----+\n|  a |\n+----+"), "+----+\n|  a |\n+----+")


class FullScreenTest(unittest.TestCase):
    """Wide characters stay inside their box."""

    def test_emoji_in_a_panel(self):
        for line in panel("RUN", [SNAKES], 80):
            self.assertEqual(visible_length(line), 80)

    def test_emoji_in_the_editor(self):
        screen, _, _, _ = make_screen()
        screen.editor.lines = [SNAKES]
        for line in screen.editor_frame(3):
            self.assertEqual(visible_length(line), 80)

    def test_too_small_messages_fit(self):
        for text in (too_small_message(80, 23), size_problem(80, 23)):
            for line in text.split("\n"):
                self.assertLessEqual(len(line), 80)


if __name__ == "__main__":
    unittest.main()
