"""Boss 9: tests the player does not see."""
import unittest


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_edge(self):
        """87 is not hot, 88 is."""
        from legacy.controller import is_hot

        self.assertEqual((is_hot(87), is_hot(88)), (False, True))

    def test_list_untouched(self):
        """alarms keeps the list it was given."""
        from legacy.controller import alarms

        readings = [10, 20, 90]
        self.assertEqual(alarms(readings), [90])
        self.assertEqual(readings, [10, 20, 90])

    def test_trailing_space(self):
        """matches ignores trailing space."""
        from legacy.controller import matches

        self.assertTrue(matches("a\n", "a  "))
        self.assertFalse(matches("a", "b"))
