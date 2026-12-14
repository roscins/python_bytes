"""Tests for the robot registry."""

import unittest

import main


class RobotTests(unittest.TestCase):
    """Checks the registry, the factory and the helpers."""

    def test_subclass_registers_itself(self):
        """A class statement is enough to register a model."""
        class Welder(main.Robot):
            """A model made by the test."""

        self.assertIs(main.Robot.registry["Welder"], Welder)

    def test_factory(self):
        """make_model builds registered subclasses."""
        for name, sound in [("Lifter", "clank"), ("Sweeper", "swish")]:
            model = main.make_model(name, sound)
            self.assertEqual(model.__name__, name)
            self.assertTrue(issubclass(model, main.Robot))
            self.assertEqual(model().sound, sound)
            self.assertIs(main.Robot.registry[name], model)

    def test_tag(self):
        """tag marks a class and hands it back."""
        class Plain:
            """A class to tag."""

        self.assertIs(main.tag(Plain), Plain)
        self.assertIs(Plain.tagged, True)

    def test_read_field(self):
        """read_field looks up any name."""
        class Box:
            """An object with attributes."""

        box = Box()
        box.heat = 0
        box.owner = "Snek"
        self.assertEqual(main.read_field(box, "heat"), 0)
        self.assertEqual(main.read_field(box, "owner"), "Snek")
        self.assertEqual(main.read_field(box, "fuel"), "missing")
