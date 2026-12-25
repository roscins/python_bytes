"""Boss 6: tests the player does not see."""
import unittest


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_worker_is_abstract(self):
        """A plain Worker cannot be built."""
        from plant.robots import Worker

        with self.assertRaises(TypeError):
            Worker("Nobody")

    def test_other_errors_escape(self):
        """SafeStop stops the belt but does not swallow other errors."""
        from plant.belt import Belt
        from plant.faults import SafeStop

        belt, log = Belt(), []
        belt.speed = 3.0
        with self.assertRaises(KeyError):
            with SafeStop(belt, log):
                raise KeyError("lost")
        self.assertEqual((belt.speed, log), (0.0, []))

    def test_belt_stops_after_a_part(self):
        """The belt is at rest again after a finished part."""
        from plant.line import Line, default_workers

        line = Line(1.0, default_workers())
        line.handle("start")
        line.handle("20")
        self.assertEqual(line.belt.speed, 0.0)
        self.assertEqual(line.parts, 1)


    def test_failed_part_is_not_done(self):
        """A worker that raises a fault has not finished the part."""
        from plant.line import Line, default_workers

        workers = default_workers()
        line = Line(20.0, workers)
        line.handle("start")
        line.handle("60")
        self.assertEqual([workers[0].done, workers[1].done], [0, 0])
