"""Tests of the fuzzer itself (tools/fuzz.py)."""

import sys
import unittest

if not sys.platform.startswith("linux"):
    raise unittest.SkipTest("the fuzzer needs Linux")

from engine.screens import CONTINUE_PROMPT
from tools.fuzzing.drivers import run_plan
from tools.fuzzing.invariants import plain_problems
from tools.fuzzing.landlock import abi_version
from tools.fuzzing.players import FORBIDDEN, answer, levels, mutate, plan
from tools.fuzzing.screen import Screen
from tools.fuzzing.shrink import shrink


class PartsTest(unittest.TestCase):
    """The pieces that need no game process."""

    def test_a_seed_always_gives_the_same_game(self):
        self.assertEqual(plan(4711), plan(4711))

    def test_mutations_that_could_harm_are_thrown_away(self):
        import random

        self.assertEqual(mutate('import os\nos.remove("x")', random.Random(1)), "")
        self.assertTrue(FORBIDDEN.search('open("/etc/x")'))

    def test_screen_places_text_and_notices_overflow(self):
        screen = Screen()
        screen.feed("\x1b[?1049h\x1b[2;3Hhi\x1b[")
        screen.feed("3;1H" + "x" * 81)
        self.assertEqual(screen.line(1), "  hi")
        self.assertIsNotNone(screen.overflow)

    def test_plain_output_must_fit(self):
        self.assertEqual(plain_problems("> " + "a b " * 20 + "\n"), [])
        self.assertEqual(plain_problems("a b " * 30)[0][0], "width")

    def test_a_line_drawn_again_by_ctrl_l_is_typing_not_the_game(self):
        """Readline homes, clears and echoes; the game clears, then moves to a row."""
        screen = Screen()
        screen.feed("\x1b[?1049h\x1b[24;1H\x1b[H\x1b[2J" + "a" * 90)
        self.assertIsNone(screen.overflow)
        screen.feed("\x1b[2J\x1b[H" + "a" * 90)
        self.assertIsNotNone(screen.overflow)


    def test_unechoed_prompts_do_not_count_as_width(self):
        """In a pipe the answer starts on the prompt's row; a terminal would not."""
        answer = "word " * 15
        for prompt in (CONTINUE_PROMPT, "Press Enter to go back. ", "Type yes to start a new game: "):
            self.assertEqual(plain_problems(prompt + answer + "\n"), [])
        self.assertEqual(plain_problems(CONTINUE_PROMPT + "word " * 17 + "\n")[0][0], "width")

    def test_shrink_keeps_only_what_is_needed(self):
        steps = shrink(list(range(40)), lambda s: 7 in s and 31 in s)
        self.assertEqual(steps, [7, 31])


@unittest.skipUnless(abi_version() >= 1, "needs Linux with Landlock")
class GameTest(unittest.TestCase):
    """One short game in each mode."""

    def test_a_wave_can_be_solved_in_both_modes(self):
        for mode in ("line", "key"):
            steps = [answer(levels()[0], 1)]
            result = run_plan({"seed": 0, "player": "x", "mode": mode, "unlocked": False,
                               "steps": steps})
            self.assertEqual(result["problems"], [], mode)


if __name__ == "__main__":
    unittest.main()
