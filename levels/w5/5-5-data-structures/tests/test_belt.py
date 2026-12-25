"""5-5: the repaired Belt must use a deque."""
import unittest
from collections import deque


class BeltTest(unittest.TestCase):
    """Serving must take one step."""

    def test_belt_uses_a_deque(self):
        """Belt keeps its parts in a deque."""
        from main import Belt

        values = vars(Belt()).values()
        self.assertTrue(any(isinstance(value, deque) for value in values))
