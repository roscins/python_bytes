"""9-2: checks that Alarm really tells its listeners."""
import unittest

import main


class AlarmTest(unittest.TestCase):
    """What the printed log cannot show."""

    def test_listeners_are_called_in_order(self):
        """raise_alarm() calls every subscriber, first come, first told."""
        alarm = main.Alarm()
        heard = []
        alarm.subscribe(lambda text: heard.append("one " + text))
        alarm.subscribe(lambda text: heard.append("two " + text))
        alarm.raise_alarm("x")
        self.assertEqual(heard, ["one x", "two x"],
                         "raise_alarm must call every listener in the order they signed up")
