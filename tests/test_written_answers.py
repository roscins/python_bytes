"""Tests for written waves."""

import unittest

from engine.level_pack import LevelError, make_wave
from grader.wave_grader import grade_wave

TABLE = {
    "kind": "debug", "mode": "written", "brief": "Why test first?", "min_words": 5,
    "model": "A test shows the bug and then proves the fix works.", "wrong": "Because.",
    "rubric": [{"point": "a test shows the bug", "words": ["bug", "fault"]},
               {"point": "it proves the fix", "words": ["fix", "prove"]},
               {"point": "it guards later changes", "words": ["later", "regress"]}],
}


class WrittenWaveTest(unittest.TestCase):
    """Loading and grading a note."""

    def test_model_passes_and_a_shrug_does_not(self):
        """Two of three points are enough; one word is not."""
        wave = make_wave(TABLE, "here")
        self.assertTrue(grade_wave(wave, wave.answer).all_passed())
        result = grade_wave(wave, wave.wrong)
        self.assertEqual(result.passed_count(), 0)
        self.assertIn("a test shows the bug", result.checks[1].message)

    def test_rubric_is_required(self):
        """A note without points cannot be graded."""
        with self.assertRaises(LevelError):
            make_wave(dict(TABLE, rubric=[]), "here")
