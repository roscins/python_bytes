"""Checks for robots.py."""
import unittest

from robots import (DeliveryRobot, Gripper, Robot, Tracked, TrackedCourier,
                    WeldingRobot, count_welders)


class SpecialistTest(unittest.TestCase):
    """The crew must have the right family tree and reports."""

    def test_reports(self):
        """Each robot reports its own data."""
        self.assertEqual(Robot("Cy", 5).report(), "Cy: 5%")
        self.assertEqual(WeldingRobot("Di", 41, 250).report(),
                         "Di: 41% weld 250")
        courier = DeliveryRobot("Ed", 33)
        courier.gripper.hold("gears")
        self.assertEqual(courier.report(), "Ed: 33% carrying gears")

    def test_empty_gripper(self):
        """A new courier carries nothing, and grippers are not shared."""
        first = DeliveryRobot("Fi", 90)
        second = DeliveryRobot("Gu", 90)
        first.gripper.hold("pipes")
        self.assertIsNone(second.gripper.item)
        self.assertEqual(second.report(), "Gu: 90% carrying None")

    def test_is_a_and_has_a(self):
        """Specialists are robots; a courier only has a gripper."""
        self.assertTrue(issubclass(WeldingRobot, Robot))
        self.assertTrue(issubclass(DeliveryRobot, Robot))
        self.assertFalse(issubclass(DeliveryRobot, Gripper))
        self.assertFalse(issubclass(Gripper, Robot))
        self.assertIsInstance(DeliveryRobot("Hal", 1).gripper, Gripper)

    def test_extends_parent_report(self):
        """Subclasses build on Robot.report() instead of copying it."""
        original = Robot.report
        Robot.report = lambda self: "BASE"
        try:
            self.assertEqual(WeldingRobot("Di", 4, 2).report(), "BASE weld 2")
            self.assertEqual(DeliveryRobot("Ed", 3).report(),
                             "BASE carrying None")
        finally:
            Robot.report = original

    def test_tracked_courier(self):
        """Tracked comes before DeliveryRobot in the MRO."""
        self.assertEqual(TrackedCourier.__bases__, (Tracked, DeliveryRobot))
        courier = TrackedCourier("Io", 12)
        courier.gripper.hold("wire")
        self.assertEqual(courier.report(), "Io: 12% carrying wire [tracked]")

    def test_count_welders(self):
        """Count welders and their subclasses, nothing else."""
        class SpotWelder(WeldingRobot):
            """A more special welder."""

        crew = [WeldingRobot("A", 1, 2), DeliveryRobot("B", 1),
                SpotWelder("C", 1, 2), Robot("D", 1)]
        self.assertEqual(count_welders(crew), 2)
        self.assertEqual(count_welders([]), 0)


if __name__ == "__main__":
    unittest.main()
