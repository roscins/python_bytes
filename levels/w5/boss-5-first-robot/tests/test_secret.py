"""Boss 5: tests the player does not see."""
import unittest
from collections import deque


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_adding_keeps_both(self):
        """Adding two vectors changes neither of them."""
        from robot.parts import Vector2D

        first, second = Vector2D(1, 1), Vector2D(2, 3)
        self.assertEqual(first + second, Vector2D(3, 4))
        self.assertEqual((first, second), (Vector2D(1, 1), Vector2D(2, 3)))

    def test_queue_length(self):
        """len() of a queue counts the waiting commands."""
        from robot.parts import CommandQueue

        queue = CommandQueue()
        queue.add("N")
        queue.add("S")
        self.assertEqual(len(queue), 2)
        self.assertEqual(queue.take(), "N")
        self.assertEqual(len(queue), 1)

    def test_robots_are_separate(self):
        """Two robots do not share a queue or a battery."""
        from robot.core import Robot

        first, second = Robot("A"), Robot("B")
        first.queue.add("N")
        first.run()
        self.assertEqual(len(second.queue), 0)
        self.assertEqual(second.battery.charge, 100)

    def test_queue_uses_a_deque(self):
        """CommandQueue keeps its commands in a deque."""
        from robot.parts import CommandQueue

        values = vars(CommandQueue()).values()
        self.assertTrue(any(isinstance(value, deque) for value in values))

    def test_positions_differ_in_one_axis(self):
        """(1, 2) and (1, 3) are two places."""
        from robot.parts import distinct_positions

        self.assertEqual(distinct_positions([[1, 2], [1, 3], [4, 2]]), 3)
