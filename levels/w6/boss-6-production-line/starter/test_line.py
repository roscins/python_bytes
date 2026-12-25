"""Tests for the plant package. Read them: the line must do this."""
import contextlib
import importlib
import io
import sys
import unittest


class StampWorker:
    """Not a Worker subclass, but it can work."""

    def work(self, weight):
        """Stamp the part."""
        return f"STAMP {weight}"


class LineTest(unittest.TestCase):
    """Check the promises that a printed shift does not show."""

    def test_import_is_silent(self):
        """A main guard keeps main.py quiet when another file imports it."""
        sys.modules.pop("main", None)
        screen = io.StringIO()
        with contextlib.redirect_stdout(screen):
            importlib.import_module("main")
        self.assertEqual(screen.getvalue(), "")

    def test_worker_is_abstract(self):
        """A plain Worker cannot be built."""
        from plant.robots import Worker

        with self.assertRaises(TypeError):
            Worker("Nobody")

    def test_fault_family(self):
        """Both faults are LineFaults."""
        from plant.faults import JamFault, LineFault, OverloadFault

        with self.assertRaises(LineFault):
            raise JamFault("jam")
        with self.assertRaises(LineFault):
            raise OverloadFault("heavy")

    def test_other_errors_escape(self):
        """A bug is not a line fault, but the belt still stops."""
        from plant.belt import Belt
        from plant.faults import SafeStop

        belt = Belt()
        belt.speed = 3.0
        log = []
        with self.assertRaises(KeyError):
            with SafeStop(belt, log):
                raise KeyError("bug")
        self.assertEqual(belt.speed, 0.0)
        self.assertEqual(log, [])

    def test_any_worker(self):
        """The line takes anything with a work() method."""
        from plant.line import Line

        line = Line(20.0, [StampWorker()])
        line.handle("start")
        self.assertEqual(line.handle("7"), ["BELT 20", "STAMP 7"])
        self.assertEqual(line.belt.speed, 0.0)

    def test_done_counts(self):
        """A worker that finished counts the part, even if the next one jams."""
        from plant.line import Line, default_workers

        workers = default_workers()
        line = Line(20.0, workers)
        line.handle("start")
        line.handle("40")
        self.assertEqual([workers[0].done, workers[1].done], [1, 0])

    def test_tuning(self):
        """TUNED reaches 50 within 2 seconds and never passes 55."""
        from plant.belt import TUNED, simulate

        speeds = simulate(TUNED[0], TUNED[1], TUNED[2], 50.0, 5.0, 200, 0.05)
        self.assertLess(max(speeds), 55)
        for speed in speeds[40:]:
            self.assertLess(abs(speed - 50), 2)


if __name__ == "__main__":
    unittest.main()
