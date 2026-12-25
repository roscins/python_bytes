"""Run every exam question and compare the result with its stored answer."""

import ast
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.exam import MOST_LINES, bank_question, load_bank
from engine.level_pack import load_levels
from grader.checks import normalise_output
from grader.progression import check_code, load_curriculum

WEEKS = [34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45]
# Questions aimed at per course week (docs/design/phase-9-exam-bank.md).
WEIGHTS = dict(zip(WEEKS, [50, 55, 40, 40, 50, 45, 45, 40, 45, 45, 45]))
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


def shape(code):
    """Return the syntax tree of `code`, so comments and layout do not count."""
    return ast.dump(ast.parse(code.strip("\n")))


def every_output():
    """Return what each question's code prints, as a list in bank order."""
    return [run(item["code"].strip("\n"), {"__name__": "__main__"}) for item in load_bank()]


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
        """No two questions have the same code, however it is laid out."""
        codes = [shape(item["code"]) for item in self.bank]
        self.assertEqual(len(codes), len(set(codes)))

    def test_no_repeat_of_level_waves(self):
        """No question repeats a predict wave of a level."""
        waves = {shape(wave.code) for level in load_levels(LEVELS_FOLDER)
                 for wave in level.waves if wave.mode == "predict" and not wave.files}
        self.assertEqual([item["code"] for item in self.bank if shape(item["code"]) in waves], [])

    def test_weeks_are_weighted(self):
        """Each week has close to its share of the bank."""
        for week, wanted in WEIGHTS.items():
            count = sum(1 for item in self.bank if item["week"] == week)
            self.assertLessEqual(abs(count - wanted), 6, (week, count, wanted))

    def test_options_differ(self):
        """An explain question has three different options."""
        for item in self.bank:
            if item["kind"] == "explain":
                self.assertEqual(len(set(item["options"])), 3, item["ask"])

    def test_length_does_not_give_the_answer(self):
        """The right option is rarely told apart by being the longest or the shortest."""
        explains = [item for item in self.bank if item["kind"] == "explain"]
        for pick in (max, min):
            hits = 0
            for item in explains:
                sizes = [len(option) for option in item["options"]]
                right = sizes["ABC".index(item["answer"])]
                hits += right == pick(sizes) and sizes.count(right) == 1
            self.assertLessEqual(hits / len(explains), 0.45, pick.__name__)

    def test_outputs_do_not_depend_on_the_hash_seed(self):
        """Another Python process prints the same, so no answer is left to chance."""
        program = ("import json; from tests.test_exam_bank import every_output; "
                   "print(json.dumps(every_output()))")
        printed = []
        for seed in ("1", "2"):
            done = subprocess.run([sys.executable, "-c", program], capture_output=True, text=True,
                                  cwd=LEVELS_FOLDER.parent, check=True,
                                  env={**os.environ, "PYTHONHASHSEED": seed})
            printed.append(json.loads(done.stdout))
        self.assertEqual(printed[0], printed[1])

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
