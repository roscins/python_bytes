"""Every screen of the real game fits an 80 x 24 window, in full screen, --plain and --accessible."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.commands import handle_line
from engine.exam import ask_question, build_pool
from engine.game_state import GameState
from engine.key_display import KeyDisplay
from engine.level_pack import load_levels
from engine.level_screen import boss_intro_text, intro_text, wave_screen_text
from engine.loop import GameLoop, plain_writer, show_answer
from engine.screens import CONTINUE_PROMPT, split_screens
from engine.shop import SKINS
from engine.wave_screen import WaveScreen
from render.ansi import strip_ansi, visible_length
from tests.test_display import FakeKeyboard, FakeTerminal

COLUMNS = 80
ROWS = 24
# The body of the full screen, and the status line under it.
WAVE_ROWS = 19
MENU_COMMANDS = ["map", "help", "stats", "shop", "codex", "where", "hint", "nonsense"]


def real_state(plain):
    """Return the real game with every level cleared and coins to spend."""
    state = GameState(load_levels(LEVELS_FOLDER))
    state.plain = plain
    state.cleared = [level.id for level in state.levels]
    state.coins = 9999
    return state


class PlainWindow:
    """What a plain window shows between two pauses."""

    def __init__(self):
        """Start with an empty window."""
        self.pages = []
        self.lines = []
        self.write = plain_writer(self.collect)

    def collect(self, text):
        """Add what was written to the page on screen."""
        self.lines.extend(text.split("\n"))

    def read(self, prompt):
        """Press Enter at a pause: the prompt is the page's last line."""
        self.pages.append(self.lines + [prompt])
        self.lines = []
        return ""

    def show(self, answer):
        """Show an answer as the game does and return all its pages."""
        self.pages = []
        show_answer(answer, self.write, lambda seconds: None, self.read)
        self.read("> ")
        return self.pages


class PlainScreensFit(unittest.TestCase):
    """--plain: no screen is taller or wider than the window."""

    def check(self, name, answer):
        """Fail if any page of `answer` does not fit."""
        for page in PlainWindow().show(answer):
            with self.subTest(screen=name):
                self.assertLessEqual(len(page), ROWS, "\n".join(page))
                self.assertLessEqual(max(map(visible_length, page)), COLUMNS)
                self.assertNotIn("\x1b", "".join(page))

    def test_every_level_and_wave(self):
        """Intros and waves."""
        state = real_state(plain=True)
        for level in state.levels:
            intro = boss_intro_text if level.boss else intro_text
            self.check(level.id, intro(level))
            for number in range(1, len(level.waves) + 1):
                text = wave_screen_text(level, number, state.wave_text(level, number), plain=True)
                self.check(f"{level.id} wave {number}", text)

    def test_menus_shop_and_codex(self):
        """The commands outside a wave, and every skin's shop line."""
        state = real_state(plain=True)
        commands = MENU_COMMANDS + [f"buy {name}" for name in SKINS]
        for command in commands:
            self.check(command, handle_line(state, command))

    def test_every_exam_question(self):
        """A question, with the last lines of a long typed answer."""
        state = real_state(plain=True)
        for question in build_pool(state.levels, state.cleared):
            screens = []
            typed = iter(["1"] * 6 + [""])

            def ask(text):
                """Keep the screen and type the next line."""
                screens.append(text)
                return next(typed)

            ask_question(question, "Question 10 of 10 · 9:59 left", ask)
            with self.subTest(question=question.text[:80]):
                self.assertLess(len(screens[-1].split("\n")), ROWS)

    def test_skipping_shows_the_whole_last_screen(self):
        """ "s" skips to the start of the last screen, not to its last page."""
        answer = "first\f" + "\n".join(f"line {number}" for number in range(40))
        window = PlainWindow()
        replies = iter(["s", ""])
        show_answer(answer, window.write, lambda seconds: None, lambda prompt: next(replies))
        self.assertIn("line 0", window.lines)
        self.assertIn("line 39", window.lines)

    def test_skipping_within_the_last_screen_drops_no_page(self):
        """ "s" on a page of a long last screen still shows every line."""
        answer = "\n".join(f"line {number}" for number in range(60))
        window = PlainWindow()
        show_answer(answer, window.write, lambda seconds: None, lambda prompt: "s")
        self.assertEqual(window.lines, answer.split("\n"))

    def test_a_command_typed_at_a_pause_is_kept(self):
        """The rest of the text is written and the command is returned."""
        window = PlainWindow()
        answer = "\n".join(f"line {number}" for number in range(60))
        typed = show_answer(answer, window.write, lambda seconds: None, lambda prompt: "map")
        self.assertEqual(typed, "map")
        self.assertIn("line 59", window.lines)

    def test_accessible_shows_only_the_last_frame(self):
        """--accessible never redraws."""
        state = real_state(plain=True)
        state.accessible = True
        window = PlainWindow()
        loop = GameLoop(state, window.read, window.write, lambda seconds: None, None, None, None)
        loop.present(["first frame", "last frame"])
        self.assertNotIn("first frame", window.lines)
        self.assertIn("last frame", window.lines)
        self.assertNotIn(CONTINUE_PROMPT, window.lines)


class FullScreenFits(unittest.TestCase):
    """The full screen cuts what does not fit, so nothing may need cutting."""

    def setUp(self):
        """The wave screen of the real game on a fake 80 x 24 terminal."""
        self.state = real_state(plain=False)
        terminal = FakeTerminal()
        self.display = KeyDisplay(self.state, terminal.write, FakeKeyboard(), size=terminal.size,
                                  sleep=terminal.sleep, delay=0)
        self.screen = WaveScreen(self.display, self.state, lambda: None)

    def open(self, level, number):
        """Open one wave of one level."""
        self.state.current_level = level.id
        self.state.current_wave = number
        self.state.coding = True
        self.state.boss_fight = None
        self.screen.open()
        return self.screen.lines(WAVE_ROWS)

    def test_every_wave(self):
        """The task, the code, the file names and the panel all fit."""
        for level in self.state.levels:
            for number in range(1, len(level.waves) + 1):
                lines = self.open(level, number)
                with self.subTest(level=level.id, wave=number):
                    self.assertEqual(len(lines), WAVE_ROWS)
                    self.assertLessEqual(max(map(visible_length, lines)), COLUMNS)
                    shown = strip_ansi("\n".join(lines))
                    for path in level.waves[number - 1].project:
                        self.assertIn(path, shown)

    def test_every_text_page(self):
        """Intros, menus, shop and Codex."""
        state = self.state
        answers = [intro_text(level) for level in state.levels if not level.boss]
        answers += [boss_intro_text(level) for level in state.levels if level.boss]
        answers += [handle_line(state, command) for command in MENU_COMMANDS]
        state.coding = False
        for answer in answers:
            for screen in split_screens(answer):
                for page in self.display.pages_of(screen):
                    with self.subTest(screen=screen[:60]):
                        self.assertLessEqual(len(page), self.display.height())
                        self.assertLessEqual(max(map(visible_length, page), default=0), COLUMNS)

    def test_long_code_to_read_scrolls(self):
        """Up and Down reach all of a predict wave's code, and the answer stays on screen."""
        for level in self.state.levels:
            for number, wave in enumerate(level.waves, 1):
                if wave.mode != "predict":
                    continue
                self.open(level, number)
                if not self.screen.code_max:
                    continue
                seen = ""
                for _ in range(self.screen.code_max):
                    seen += strip_ansi("\n".join(self.screen.lines(WAVE_ROWS)))
                    self.screen.press("down")
                last = strip_ansi("\n".join(self.screen.lines(WAVE_ROWS)))
                self.assertIn("YOUR ANSWER", last)
                for line in self.screen.code_to_read():
                    self.assertIn(strip_ansi(line).strip(), seen + last)
                self.screen.press("up")
                self.assertEqual(self.screen.code_top, self.screen.code_max - 1)
                return
        self.fail("no predict wave has code longer than the window")


if __name__ == "__main__":
    unittest.main()
