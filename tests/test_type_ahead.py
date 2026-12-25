"""Frames are skipped while typed keys are still waiting."""

import unittest

from engine.key_display import KeyDisplay


class Keys:
    """A keyboard that says whether keys wait."""

    waiting = True

    def pending(self):
        """Return True while keys wait."""
        return self.waiting

    def read_key(self, timeout=None):
        """Return no key."""
        return None


class TypeAheadTest(unittest.TestCase):
    """The screen is drawn once the typed keys are used up."""

    def test_frame_waits_for_the_last_key(self):
        """A skipped frame is written when nothing more waits."""
        written = []
        keys = Keys()
        display = KeyDisplay(None, written.append, keys, size=lambda: (80, 24))
        display.hud = lambda: ["", ""]
        display.draw(["hello"])
        self.assertEqual(written, [])
        keys.waiting = False
        display.poll_key()
        self.assertIn("hello", "".join(written))
