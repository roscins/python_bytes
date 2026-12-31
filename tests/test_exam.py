"""Tests for exam mode."""

import random
import unittest

from engine.__main__ import LEVELS_FOLDER, hold_exam
from engine.exam import EXAM_SECONDS, build_pool, questions_of, run_exam
from engine.level_pack import load_levels
from engine.title import EXAM, SaveInfo, options_for


class ExamTest(unittest.TestCase):
    """The pool, the grading, the clock and the title menu."""

    def setUp(self):
        """Load the game and the questions of World 1."""
        self.levels = load_levels(LEVELS_FOLDER)
        world = [level.id for level in self.levels if level.world == 1]
        self.pool = build_pool(self.levels, world)

    def answering(self, pool, shown):
        """Return an ask() that answers every question correctly."""
        lines = []

        def ask(screen):
            """Give the next line of the right answer."""
            if not lines:
                question = next(q for q in pool if f"\n\n{q.text}\n" in screen)
                lines.extend(question.answer.rstrip("\n").split("\n") + [""]
                             if question.typed_output else [question.answer.lower()])
            return lines.pop(0)
        return ask

    def test_nothing_cleared_no_questions(self):
        """A new player has no exam."""
        self.assertEqual(build_pool(self.levels, []), [])
        self.assertNotIn(EXAM, [choice for choice, _ in options_for(SaveInfo("ok"))])

    def test_all_right(self):
        """Right answers are counted per topic."""
        shown = []
        run_exam(self.pool, self.answering(self.pool, shown), shown.append, random.Random(1))
        total = min(10, len(self.pool))
        self.assertIn(f"Total {total}/{total} (100 %)", shown[-1])
        self.assertIn("World 1", shown[-1])

    def test_the_right_letter_counts_in_either_case(self):
        """The levels write their answers as a, b, c and the bank as A, B, C."""
        from_levels = [question for level in self.levels for question in questions_of(level)]
        everything = build_pool(self.levels, [level.id for level in self.levels])
        self.assertTrue(any(not question.typed_output for question in from_levels))
        for question in everything:
            if not question.typed_output:
                with self.subTest(question=question.text[:60]):
                    self.assertTrue(question.is_right(question.answer.lower()))
                    self.assertTrue(question.is_right(f" {question.answer.upper()} "))
                    self.assertFalse(question.is_right(""))

    def test_time_runs_out(self):
        """A late answer does not count."""
        times = iter([0, 0, EXAM_SECONDS + 1, EXAM_SECONDS + 1, EXAM_SECONDS + 1])
        shown = []
        run_exam(self.pool[:1], lambda screen: "", shown.append, clock=lambda: next(times))
        self.assertIn("Total 0/1", shown[-1])

    def test_accessible_mode_has_no_time_limit(self):
        """Without a limit a late answer counts and no countdown is shown."""
        minutes_later = iter(range(0, 100 * EXAM_SECONDS, EXAM_SECONDS + 1))
        screens = []
        answer = self.answering(self.pool, [])

        def ask(screen):
            """Remember the question, then answer it."""
            screens.append(screen)
            return answer(screen)

        run_exam(self.pool, ask, screens.append, random.Random(1),
                 clock=lambda: next(minutes_later), timed=False)
        total = min(10, len(self.pool))
        self.assertIn(f"Total {total}/{total} (100 %)", screens[-1])
        self.assertNotIn(" left", screens[0].split("\n")[0])

    def test_hold_exam_passes_the_setting_on(self):
        """The title screen's exam shows a countdown only when it is timed."""
        for timed in (True, False):
            written = []
            hold_exam(self.pool[:1], lambda prompt: "", written.append, timed=timed)
            self.assertEqual(" left" in written[0].split("\n")[0], timed)
