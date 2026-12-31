"""The cap on typed text, and the stop on a Python that uses libedit."""

import contextlib
import io
import types
import unittest
from unittest import mock

from engine import __main__ as game
from engine.editor import MAX_TYPED_LETTERS, Editor
from engine.terminal import enable_line_editing, libedit_problem


def fake_readline(description, **extra):
    """Return an importer that gives a readline module with this description."""
    return lambda name: types.SimpleNamespace(__doc__=description, **extra)


class TypedLineCapTest(unittest.TestCase):
    """No typed line is longer than MAX_TYPED_LETTERS."""

    def test_the_cap_is_two_thousand_letters(self):
        """The limit is the agreed one."""
        self.assertEqual(MAX_TYPED_LETTERS, 2000)

    def test_a_long_line_is_cut_and_the_player_is_told(self):
        """The first 2,000 letters are kept."""
        warnings = []
        read = game.capped_reader(lambda prompt: "a" * 2001, warnings.append)
        self.assertEqual(read("> "), "a" * 2000)
        self.assertEqual(len(warnings), 1)

    def test_a_line_at_the_limit_is_left_alone(self):
        """Exactly 2,000 letters is allowed."""
        warnings = []
        read = game.capped_reader(lambda prompt: "a" * 2000, warnings.append)
        self.assertEqual(read("> "), "a" * 2000)
        self.assertEqual(warnings, [])

    def test_the_editor_line_stops_growing(self):
        """A full line in the editor takes no more letters."""
        editor = Editor("a" * 1999)
        editor.go_to_end()
        editor.press("b")
        editor.press("c")
        self.assertEqual(editor.lines, ["a" * 1999 + "b"])


class LibeditTest(unittest.TestCase):
    """The game says why it cannot run with libedit."""

    def test_libedit_is_found_by_backend_and_by_description(self):
        """Python 3.13 names the backend; 3.12 only says it in the description."""
        for importer in (fake_readline("x", backend="editline"),
                         fake_readline("Command line editing using libedit readline.")):
            self.assertIn("libedit", libedit_problem(importer, platform="linux"))

    def test_gnu_readline_is_fine(self):
        """The usual Linux Python starts."""
        importer = fake_readline("using GNU readline.", backend="readline")
        self.assertIsNone(libedit_problem(importer, platform="linux"))

    def test_macos_does_not_load_readline_so_it_is_fine(self):
        """macOS Pythons often have libedit, which the game never loads."""
        importer = fake_readline("libedit readline", backend="editline")
        self.assertIsNone(libedit_problem(importer, platform="darwin"))

    def test_macos_never_imports_readline(self):
        """Loading it there would stop SIGTERM from ending input()."""
        importer = mock.Mock()
        self.assertIsNone(libedit_problem(importer, platform="darwin"))
        self.assertFalse(enable_line_editing(importer, platform="darwin"))
        importer.assert_not_called()

    def test_the_game_stops_with_the_message(self):
        """main() prints the problem and returns 1 without starting the game."""
        errors = io.StringIO()
        with mock.patch.object(game, "libedit_problem", return_value="no libedit"), \
                mock.patch.object(game, "run_game") as run_game, \
                mock.patch.object(game, "make_output_safe"), \
                contextlib.redirect_stderr(errors):
            self.assertEqual(game.main([]), 1)
        run_game.assert_not_called()
        self.assertEqual(errors.getvalue(), "no libedit\n")


if __name__ == "__main__":
    unittest.main()
