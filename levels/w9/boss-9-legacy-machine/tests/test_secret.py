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

    def test_named_limit(self):
        """is_hot follows MAX_TEMPERATURE, not a second 87."""
        from legacy import controller

        controller.MAX_TEMPERATURE = 50
        self.assertTrue(controller.is_hot(60))

    def test_alarm_order(self):
        """alarms keeps the order of the readings."""
        from legacy.controller import alarms

        self.assertEqual(alarms([95, 10, 88, 20, 30, 91]), [95, 88, 91])

    def test_module_docstring(self):
        """legacy/controller.py says what it is for."""
        from legacy import controller

        self.assertTrue(controller.__doc__)
