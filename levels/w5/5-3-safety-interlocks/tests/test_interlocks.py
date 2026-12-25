"""5-3: the Robot class must guard itself."""
import unittest


class InterlockTest(unittest.TestCase):
    """What the brief promises about Robot."""

    def test_setters_refuse_bad_values(self):
        """Robot refuses a bad battery or speed and keeps the old one."""
        from main import Robot

        robot = Robot(50, 5)
        for name, value in (("battery", -1), ("battery", 101),
                            ("speed", -1), ("speed", 11)):
            with self.assertRaises(ValueError):
                setattr(robot, name, value)
        self.assertEqual((robot.battery, robot.speed), (50, 5))

    def test_setters_accept_the_limits(self):
        """Robot accepts the limits and checks them in __init__."""
        from main import Robot

        robot = Robot(0, 10)
        robot.battery, robot.speed = 100, 0
        self.assertEqual((robot.battery, robot.speed), (100, 0))
        self.assertEqual((robot._battery, robot._speed), (100, 0))
        with self.assertRaises(ValueError):
            Robot(101, 0)
        with self.assertRaises(ValueError):
            Robot(0, 11)
