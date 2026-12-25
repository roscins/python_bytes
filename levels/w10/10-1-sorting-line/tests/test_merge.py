"""10-1: checks that merge_sort really is a merge sort."""
import ast
import unittest
from pathlib import Path

import main

# Merge sort needs at most 4,608 comparisons for 512 parts. Insertion sort
# needs about 130,000 when the parts arrive in reverse order.
PART_COUNT = 512
MOST_COMPARISONS = 20_000


class Part:
    """A part that counts how often parts are compared."""

    comparisons = 0

    def __init__(self, size):
        """Remember the size."""
        self.size = size

    def __lt__(self, other):
        """Count and compare with <."""
        Part.comparisons += 1
        return self.size < other.size

    def __gt__(self, other):
        """Count and compare with >."""
        Part.comparisons += 1
        return self.size > other.size

    def __le__(self, other):
        """Count and compare with <=."""
        Part.comparisons += 1
        return self.size <= other.size

    def __ge__(self, other):
        """Count and compare with >=."""
        Part.comparisons += 1
        return self.size >= other.size


class MergeTest(unittest.TestCase):
    """What the printed list cannot show."""

    def test_own_sorting(self):
        """The code does not use sorted or .sort."""
        tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                self.assertNotEqual(node.id, "sorted")
            if isinstance(node, ast.Attribute):
                self.assertNotEqual(node.attr, "sort")

    def test_list_unchanged(self):
        """merge_sort returns a new list and leaves the old one alone."""
        values = [4, 1, 3]
        self.assertEqual(main.merge_sort(values), [1, 3, 4])
        self.assertEqual(values, [4, 1, 3])

    def test_few_comparisons(self):
        """512 parts in reverse order need few comparisons."""
        parts = [Part(size) for size in range(PART_COUNT, 0, -1)]
        result = main.merge_sort(parts)
        self.assertEqual([part.size for part in result], list(range(1, PART_COUNT + 1)))
        self.assertLess(Part.comparisons, MOST_COMPARISONS, "too many comparisons for a merge sort")
