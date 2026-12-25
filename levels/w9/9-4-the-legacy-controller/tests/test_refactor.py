"""9-4: checks that the old function was really replaced."""
import unittest

import main


class RefactorTest(unittest.TestCase):
    """What the printed count cannot show."""

    def test_old_name_is_gone(self):
        """The unclear function f is removed."""
        self.assertFalse(hasattr(main, "f"))

    def test_documented(self):
        """count_above has a docstring."""
        self.assertTrue(main.count_above.__doc__)
