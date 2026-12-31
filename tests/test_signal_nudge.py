"""A stop signal that Python missed is sent again; long output is wrapped quickly."""

import signal
import threading
import time
import unittest
from unittest import mock

from engine import shutdown
from render.ansi import split_cells


class NudgeTest(unittest.TestCase):
    """SignalNudger sends the signal again only while it is still needed."""

    def make(self):
        """Return a waiting guard, the list of sent signals and a nudger."""
        guard = shutdown.ShutdownGuard()
        guard.is_waiting = True
        sent = []

        def send(thread_id, number):
            """Record the signal and act as the handler would."""
            sent.append(number)
            guard.requested = True

        return guard, sent, shutdown.SignalNudger(guard, send)

    def test_a_missed_signal_is_sent_again(self):
        """The handler has not run, so the signal goes out once more."""
        guard, sent, nudger = self.make()
        with mock.patch.object(shutdown, "NUDGE_SECONDS", 0):
            nudger.nudge(signal.SIGTERM)
        self.assertEqual(sent, [signal.SIGTERM])

    def test_nothing_is_sent_if_the_handler_ran_or_a_command_is_running(self):
        """A second signal would stop a command halfway."""
        for name, value in (("requested", True), ("is_waiting", False)):
            guard, sent, nudger = self.make()
            setattr(guard, name, value)
            with mock.patch.object(shutdown, "NUDGE_SECONDS", 0):
                nudger.nudge(signal.SIGTERM)
            self.assertEqual(sent, [])

    @unittest.skipUnless(hasattr(signal, "pthread_kill"), "no pthread_kill here")
    def test_the_thread_sees_a_real_signal_and_ends_when_stopped(self):
        """With a handler that does nothing, the watcher sends the signal again."""
        guard, sent, nudger = self.make()
        old = signal.signal(signal.SIGTERM, lambda number, frame: None)
        try:
            with mock.patch.object(shutdown, "NUDGE_SECONDS", 0.01):
                nudger.start()
                signal.raise_signal(signal.SIGTERM)
                deadline = time.monotonic() + 5
                while not sent and time.monotonic() < deadline:
                    time.sleep(0.01)
                nudger.stop()
        finally:
            signal.signal(signal.SIGTERM, old)
        self.assertEqual(sent, [signal.SIGTERM])
        self.assertIsNone(nudger.thread)
        self.assertEqual(threading.current_thread(), threading.main_thread())


class SplitCellsTest(unittest.TestCase):
    """Wrapping a huge line must not freeze the plain mode."""

    def test_a_hundred_thousand_letters_wrap_quickly(self):
        """The time grows with the length, not with its square."""
        started = time.monotonic()
        pieces = split_cells("Q" * 100_000, 80)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual("".join(pieces), "Q" * 100_000)

    def test_wide_and_zero_width_characters_are_counted(self):
        """Japanese takes two cells; an accent takes none."""
        self.assertEqual(split_cells("日本語", 4), ["日本", "語"])
        self.assertEqual(split_cells("e\u0301e\u0301", 2), ["e\u0301e\u0301"])
        self.assertEqual(split_cells("日", 1), ["日"])


if __name__ == "__main__":
    unittest.main()
