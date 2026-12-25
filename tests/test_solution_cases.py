"""Every level and boss: typical mistakes must fail, other good solutions must pass.

The cases are data, in tests/solution_cases.py. Graded in parallel threads,
because each check starts its own Python process.
"""

import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from engine.level_pack import load_level
from grader.wave_grader import grade_wave
from tests.solution_cases import VALID, WRONG

LEVELS = Path(__file__).resolve().parent.parent / "levels"
# How many cases are graded at the same time.
WORKERS = 8


def load_all_levels():
    """Return {level id: Level} for every level file."""
    levels = {}
    for path in LEVELS.glob("w*/*/level.toml"):
        level = load_level(path)
        levels[level.id] = level
    return levels


def changed(text, pairs):
    """Return `text` with each (old, new) pair replaced; every old text must be there."""
    for old, new in pairs:
        if old not in text:
            raise ValueError(f"the text to replace is not there: {old!r}")
        text = text.replace(old, new)
    return text


def solution_of(wave, change):
    """Return what the player hands in for one case.

    `change` is a whole text, a list of (old, new) pairs for the right
    solution, or for a project {file: list of pairs or whole text}.
    """
    if isinstance(change, str):
        return change
    if isinstance(change, list):
        right = wave.reference if wave.mode is None else wave.answer
        return changed(right, change)
    files = {}
    for path in wave.editable():
        files[path] = wave.reference.get(path, wave.starter[path])
    for path, edit in change.items():
        files[path] = edit if isinstance(edit, str) else changed(files[path], edit)
    return files


class SolutionCaseTests(unittest.TestCase):
    """Grade every case of tests/solution_cases.py."""

    @classmethod
    def setUpClass(cls):
        """Load the levels once."""
        cls.levels = load_all_levels()

    def grade(self, case):
        """Return (case, True if every check passed, the names of the failed checks)."""
        level_id, number, _, change = case
        wave = self.levels[level_id].waves[number]
        result = grade_wave(wave, solution_of(wave, change))
        failed = [f"{check.name}: {check.message}" for check in result.checks if not check.passed]
        return case, result.all_passed(), failed

    def grade_all(self, cases):
        """Grade the cases, several at a time."""
        with ThreadPoolExecutor(WORKERS) as pool:
            return list(pool.map(self.grade, cases))

    def test_valid_alternatives_pass(self):
        """A solution written another way passes every check."""
        for case, passed, failed in self.grade_all(VALID):
            with self.subTest(level=case[0], wave=case[1], case=case[2]):
                self.assertTrue(passed, failed)

    def test_typical_mistakes_fail(self):
        """A typical mistake fails at least one check."""
        for case, passed, _ in self.grade_all(WRONG):
            with self.subTest(level=case[0], wave=case[1], case=case[2]):
                self.assertFalse(passed, "this wrong solution passes every check")

    def test_wrong_code_is_readable(self):
        """A wrong solution must fail for its mistake, not for a typing error."""
        for level_id, number, description, change in WRONG:
            wave = self.levels[level_id].waves[number]
            if wave.mode is not None:
                continue
            solution = solution_of(wave, change)
            files = solution if isinstance(solution, dict) else {"main.py": solution}
            for text in files.values():
                with self.subTest(level=level_id, case=description):
                    compile(text, level_id, "exec")

    def test_every_level_is_covered(self):
        """Each level has two mistakes and one alternative, and so has each quiz wave."""
        for level_id, level in self.levels.items():
            with self.subTest(level=level_id):
                self.assertGreaterEqual(sum(case[0] == level_id for case in WRONG), 2)
                self.assertGreaterEqual(sum(case[0] == level_id for case in VALID), 1)
            for number, wave in enumerate(level.waves):
                if wave.mode is None:
                    continue
                with self.subTest(level=level_id, wave=number):
                    self.assertTrue(any(case[:2] == (level_id, number) for case in WRONG))
                    self.assertTrue(any(case[:2] == (level_id, number) for case in VALID))


if __name__ == "__main__":
    unittest.main()
