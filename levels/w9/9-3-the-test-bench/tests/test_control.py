"""9-3: checks on both sides of the cooling rule."""
import unittest
from unittest.mock import Mock

import main


class ControlTest(unittest.TestCase):
    """The printed lines only show fan.start, so fan.stop is checked here."""

    def test_below_the_limit(self):
        """At 69 the fan is stopped and not started."""
        fan = Mock()
        main.control(69, fan)
        fan.stop.assert_called_once()
        fan.start.assert_not_called()

    def test_at_the_limit(self):
        """At 70 the fan is started and not stopped."""
        fan = Mock()
        main.control(70, fan)
        fan.start.assert_called_once()
        fan.stop.assert_not_called()
