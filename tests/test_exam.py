"""Tests for exam mode."""

import random
import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.exam import EXAM_SECONDS, build_pool, run_exam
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

    def test_time_runs_out(self):
        """A late answer does not count."""
        times = iter([0, 0, EXAM_SECONDS + 1, EXAM_SECONDS + 1, EXAM_SECONDS + 1])
        shown = []
        run_exam(self.pool[:1], lambda screen: "", shown.append, clock=lambda: next(times))
        self.assertIn("Total 0/1", shown[-1])
