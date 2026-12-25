"""Checks for the parts rack."""

import unittest

from main import PartsRack


class TestPartsRack(unittest.TestCase):
    """PartsRack must behave like a list without being one."""

    def setUp(self):
        """Make a rack of four parts."""
        self.rack = PartsRack(["cog", "fan", "led", "nut"])

    def test_not_a_list(self):
        """The rack is its own class."""
        self.assertNotIsInstance(self.rack, list)

    def test_length(self):
        """len() counts the parts, whatever they are."""
        self.assertEqual(len(self.rack), 4)
        self.assertEqual(len(PartsRack([])), 0)

    def test_index(self):
        """Positions work from both ends."""
        self.assertEqual(self.rack[0], "cog")
        self.assertEqual(self.rack[2], "led")
        self.assertEqual(self.rack[-1], "nut")

    def test_bad_index(self):
        """A bad position raises IndexError."""
        with self.assertRaises(IndexError):
            self.rack[4]

    def test_slices(self):
        """A slice gives a new PartsRack."""
        middle = self.rack[1:3]
        self.assertIsInstance(middle, PartsRack)
        self.assertEqual(list(middle), ["fan", "led"])
        self.assertEqual(list(self.rack[::-2]), ["nut", "fan"])
        self.assertEqual(len(self.rack[9:]), 0)

    def test_iteration(self):
        """A for loop can walk the rack."""
        self.assertEqual([part for part in self.rack], ["cog", "fan", "led", "nut"])

    def test_any_iterable(self):
        """Any iterable can fill the rack."""
        rack = PartsRack(name for name in ("pin", "rod"))
        self.assertEqual(len(rack), 2)
        self.assertEqual(rack[1], "rod")

    def test_own_copy(self):
        """Changing the source list leaves the rack alone."""
        source = ["pin"]
        rack = PartsRack(source)
        source.append("rod")
        self.assertEqual(len(rack), 1)
        rack.receive(["nut"])
        self.assertEqual(source, ["pin", "rod"])

    def test_receive(self):
        """receive() adds to the end, from any iterable."""
        self.rack.receive(("pin", "rod"))
        self.assertEqual(len(self.rack), 6)
        self.assertEqual(self.rack[-2], "pin")
        self.assertEqual(self.rack[-1], "rod")


if __name__ == "__main__":
    unittest.main()
