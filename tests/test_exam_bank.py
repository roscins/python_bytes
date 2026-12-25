"""Run every exam question and compare the result with its stored answer."""

import contextlib
import io
import sys
import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.exam import MOST_LINES, bank_question, load_bank
from engine.level_pack import load_levels
from grader.checks import normalise_output
from grader.progression import check_code, load_curriculum

WEEKS = [34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45]
FILE_NAME = "<question>"


def run(code, names):
    """Run `code` in `names` and return what it printed."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(code, FILE_NAME, "exec"), names)
    return out.getvalue()


def trace(code, line, watch):
    """Return the repr of `watch` each time line number `line` has run."""
    seen = []
    pending = set()

    def local(frame, event, arg):
        """Read the value when the frame moves on from the watched line."""
        if frame in pending and event in ("line", "return"):
            pending.remove(frame)
            seen.append(repr(eval(watch, frame.f_globals, frame.f_locals)))
        if event == "line" and frame.f_lineno == line:
            pending.add(frame)
        return local

    def start(frame, event, arg):
        """Follow only the frames of the question's own code."""
        return local if frame.f_code.co_filename == FILE_NAME else None

    old = sys.gettrace()
    sys.settrace(start)
    try:
        run(code, {"__name__": "__main__"})
    finally:
        sys.settrace(old)
    return "\n".join(seen)


class ExamBankTest(unittest.TestCase):
    """The answers, the coverage and the limits of the bank."""

    def setUp(self):
        """Load the bank."""
        self.bank = load_bank()

    def test_answers_match_the_code(self):
        """Predict and trace answers are what Python really does."""
        for item in self.bank:
            code = item["code"].strip("\n")
            with self.subTest(week=item["week"], code=code):
                if item["kind"] == "predict":
                    printed = run(code, {"__name__": "__main__"})
                    self.assertEqual(normalise_output(printed), normalise_output(item["answer"]))
                elif item["kind"] == "trace":
                    self.assertEqual(trace(code, item["line"], item["watch"]), item["answer"])
                else:
                    names = {"__name__": "__main__"}
                    printed = run(code, names)
                    self.assertEqual(normalise_output(printed), normalise_output(item["shows"]))
                    run(item["proof"], names)
                    self.assertIn(item["answer"], "ABC")

    def test_level_predict_waves(self):
        """The predict waves of the levels print their answers too."""
        for level in load_levels(LEVELS_FOLDER):
            for wave in level.waves:
                if wave.mode == "predict" and not wave.files:
                    with self.subTest(level=level.id):
                        printed = run(wave.code.strip("\n"), {"__name__": "__main__"})
                        self.assertEqual(normalise_output(printed), normalise_output(wave.answer))

    def test_every_week_has_each_kind(self):
        """Each week has at least two questions of every kind."""
        for week in WEEKS:
            kinds = [item["kind"] for item in self.bank if item["week"] == week]
            for kind in ("explain", "predict", "trace"):
                self.assertGreaterEqual(kinds.count(kind), 2, (week, kind))

    def test_no_duplicates(self):
        """No two questions show the same code."""
        codes = [item["code"].strip("\n") for item in self.bank]
        self.assertEqual(len(codes), len(set(codes)))

    def test_fits_and_uses_taught_code(self):
        """A question fits the screen and uses only what its level allows."""
        curriculum = load_curriculum()
        for item in self.bank:
            text = bank_question(item, 0).text
            with self.subTest(text=text):
                self.assertLessEqual(len(text.split("\n")), MOST_LINES)
                self.assertLessEqual(max(map(len, text.split("\n"))), 76)
                self.assertNotIn("\n\n\n", item["answer"])
                if item["kind"] != "explain":
                    self.assertNotIn("", item["answer"].split("\n"))
                self.assertEqual(check_code(curriculum, item["level"], item["code"], "bank"), [])
