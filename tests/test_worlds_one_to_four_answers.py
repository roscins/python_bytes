"""Alternative and wrong solutions for Worlds 1-4: good code passes, mistakes fail.

Each case starts from a wave's reference solution and changes a few texts,
the way a player might write the same thing differently (or get it wrong).
"""

import unittest
from pathlib import Path

from engine.level_pack import load_level
from grader.wave_grader import grade_wave

LEVELS = Path(__file__).resolve().parent.parent / "levels"


def wave_of(level_id, index):
    """Return wave number `index` (from 0) of the level with id `level_id`."""
    start = level_id if level_id.startswith("boss-") else level_id + "-"
    world = level_id[-1] if level_id.startswith("boss-") else level_id[0]
    folder = next((LEVELS / f"w{world}").glob(start + "*"))
    return load_level(folder / "level.toml").waves[index]


# (level, wave, description, [(old text, new text), ...]) applied to the reference.
VALID = [
    ("1-4", 1, "math.isclose for the absolute comparison", [
        ('gap = abs(reading_a - reading_b)\n', 'import math\n'),
        ('gap <= 0.5', 'math.isclose(reading_a, reading_b, rel_tol=0, abs_tol=0.5)'),
        ('gap <= 0.01 * abs(reading_b)',
         'math.isclose(reading_a, reading_b, rel_tol=0, abs_tol=reading_b / 100)')]),
    ("1-5", 1, "unpacks the split line", [
        ('parts = line.strip().split("|")\ntimestamp = parts[0]\ncode = parts[1].upper()\n'
         'value = float(parts[2])',
         'timestamp, code, number = line.strip().split("|")\ncode = code.upper()\n'
         'value = float(number)')]),
    ("2-1", 2, "adds with +=", [
        ('total = first + second', 'total = first\ntotal += second')]),
    ("2-3", 2, "writes the sum out in full", [('total += packet', 'total = total + packet')]),
    ("2-4", 2, "writes the sum out in full", [('total += 1', 'total = total + 1')]),
    ("3-1", 1, "extends the shelf", [
        ('for part in delivery.split(","):\n    shelf.append(part)',
         'shelf.extend(delivery.split(","))')]),
    ("4-1", 1, "starts with dict()", [("catalogue = {}", "catalogue = dict()")]),
    ("4-3", 1, "opens through the Path", [
        ('open(source, encoding="utf-8", newline="")',
         'source.open(encoding="utf-8", newline="")'),
        ('open("summary.txt", "w", encoding="utf-8")',
         'Path("summary.txt").open("w", encoding="utf-8")')]),
    ("4-5", 1, "passes dict() as the memo", [("fib_memo(n, {}, calls)",
                                              "fib_memo(n, dict(), calls)")]),
    ("boss-4", 0, "counts in a dict()", [("counts = {}", "counts = dict()")]),
]

WRONG = [
    ("1-4", 1, "Absolute is always True", [('gap <= 0.5)', 'True)')]),
    ("1-4", 1, "< instead of <= for 0.5", [('gap <= 0.5', 'gap < 0.5')]),
    ("1-4", 1, "1 % of the wrong reading", [('abs(reading_b))', 'abs(reading_a))')]),
    ("2-2", 1, ">= 89 taken as 90", [("temperature >= 90", "temperature >= 89")]),
    ("2-2", 1, "forgets that CRITICAL keeps a warning on", [
        ('previous != "OK" and', 'previous == "WARNING" and')]),
    ("4-5", 1, "palindrome by slicing, no recursion", [
        ("    if len(text) <= 1:\n        return True\n    if text[0] != text[-1]:\n"
         "        return False\n    return is_palindrome(text[1:-1])",
         "    return text == text[::-1]")]),
    ("boss-4", 0, "total() by sum(), no recursion", [
        ("    if len(numbers) == 0:\n        return 0\n    return numbers[0] + total(numbers[1:])",
         "    return sum(numbers)")]),
    ("4-1", 1, "totals without a dict", [
        ("catalogue = {}\nfor name, count in zip(names, counts):\n"
         "    catalogue[name] = catalogue.get(name, 0) + count\n"
         "for name, total in catalogue.items():",
         "catalogue = []\nfor name in sorted(set(names), key=names.index):\n"
         "    total = 0\n    for other, count in zip(names, counts):\n"
         "        if other == name:\n            total += count\n"
         "    catalogue.append((name, total))\n"
         "for name, total in catalogue:"),
        ("print(catalogue.get(wanted, 0))",
         "print(sum(total for name, total in catalogue if name == wanted))"),
        ('sum(catalogue.values())', 'sum(counts)'),
        ('sorted(catalogue.keys())', 'sorted(set(names))'),
        ('("list", list(catalogue)), ("set", set(catalogue)), ("dict", catalogue)',
         '("list", names), ("set", set(names)), ("dict", names)')]),
    ("boss-4", 0, "counts in a list", [
        ("counts = {}", "counts = []"),
        ("counts[name] = counts.get(name, 0) + 1", "counts.append(name)"),
        ("for name, count in counts.items():\n        lines.append(f\"COUNT {name} {count}\")",
         "for name in sorted(set(counts), key=counts.index):\n"
         "        lines.append(f\"COUNT {name} {counts.count(name)}\")")]),
    ("boss-4", 0, "deepcopy instead of recursion", [
        ("    if len(numbers) == 0:\n        return 0\n    return numbers[0] + total(numbers[1:])",
         "    import copy\n    return sum(copy.deepcopy([list(numbers)])[0])")]),
]


class AnswerTests(unittest.TestCase):
    """Grade changed reference solutions."""

    def grade_case(self, level_id, index, changes):
        """Apply `changes` to the reference of a wave and grade the result."""
        wave = wave_of(level_id, index)
        code = wave.reference
        for old, new in changes:
            self.assertIn(old, code)
            code = code.replace(old, new)
        return grade_wave(wave, code)

    def test_valid_alternatives_pass(self):
        """Another good way to write the answer is accepted."""
        for level_id, index, description, changes in VALID:
            with self.subTest(level=level_id, case=description):
                result = self.grade_case(level_id, index, changes)
                failed = [check.message for check in result.checks if not check.passed]
                self.assertEqual(failed, [])

    def test_typical_mistakes_fail(self):
        """A typical mistake is not accepted."""
        for level_id, index, description, changes in WRONG:
            with self.subTest(level=level_id, case=description):
                self.assertFalse(self.grade_case(level_id, index, changes).all_passed())


if __name__ == "__main__":
    unittest.main()
