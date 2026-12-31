"""Stopping the game cleanly when the system asks it to (Ctrl-C, kill, closed window).

The rule that keeps the save safe: **a signal never saves anything itself.**
A signal can arrive in the middle of a command, when the game state is only
half updated. So:

- If the game is waiting for the player to type, nothing is half done. The
  handler raises GameInterrupted, which ends the waiting input() call. (A
  handler that simply returns would not: Python goes back to waiting.)
- If a command is running, the handler only sets `requested`. The command
  loop looks at it after the command, when the state is whole, saves, and
  stops.
- A second signal always stops at once, so the player can never get stuck.

Killing the process with kill -9 cannot be caught at all. That is why the
game also saves after every typed line (see engine/loop.py).
"""

import os
import signal
import threading
import time
from contextlib import contextmanager


class GameInterrupted(SystemExit):
    """Raised to leave the game after a signal. Its code is the exit code (128 + signal)."""


# How long the handler gets to run before the signal is sent again, and how often.
NUDGE_SECONDS = 0.2
NUDGE_TRIES = 25


class SignalNudger:
    """Sends a stop signal again if Python did not notice it.

    Python runs a signal handler only between its own steps. If the signal
    arrives while input() is busy taking in typed or pasted text, input()
    goes on waiting and the handler does not run until something else
    happens. A thread watches for this and sends the signal once more, which
    wakes input() up. Windows cannot do this, and nothing changes there.
    """

    def __init__(self, guard, send=None):
        """Remember the guard; `send(thread_id, number)` sends a signal to a thread."""
        self.guard = guard
        self.send = send or getattr(signal, "pthread_kill", None)
        self.main_thread = threading.get_ident()
        self.thread = None

    def start(self):
        """Ask Python to write every signal's number into a pipe, and watch the pipe."""
        if self.send is None:
            return
        self.read_end, self.write_end = os.pipe()
        os.set_blocking(self.write_end, False)
        self.old_wakeup = signal.set_wakeup_fd(self.write_end, warn_on_full_buffer=False)
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def watch(self):
        """Run in the thread: until the pipe closes, nudge for every stop signal."""
        while True:
            numbers = os.read(self.read_end, 1)
            if not numbers:
                return
            if numbers[0] in self.guard.stop_signals():
                self.nudge(numbers[0])

    def nudge(self, number):
        """Send `number` again until the guard has seen it, while the game waits for the player."""
        for _ in range(NUDGE_TRIES):
            time.sleep(NUDGE_SECONDS)
            if self.guard.requested or not self.guard.is_waiting:
                return
            self.send(self.main_thread, number)

    def stop(self):
        """Stop the thread and close the pipe."""
        if self.thread is None:
            return
        signal.set_wakeup_fd(self.old_wakeup)
        os.close(self.write_end)
        self.thread.join()
        os.close(self.read_end)
        self.thread = None


class ShutdownGuard:
    """Catches the stop signals and tells the game when to stop.

    Attributes:
        requested: True after the first stop signal.
        exit_code: 128 + the number of that signal, or 0.
        is_waiting: True while the game waits for the player to type.
    """

    def __init__(self):
        """Start with no stop requested and the old handlers not yet saved."""
        self.requested = False
        self.exit_code = 0
        self.is_waiting = False
        self.old_handlers = {}
        self.nudger = None

    def stop_signals(self):
        """Return the signals that mean "stop", for this operating system."""
        names = ["SIGINT", "SIGTERM", "SIGHUP", "SIGQUIT", "SIGBREAK"]
        signals = []
        for name in names:
            if hasattr(signal, name):
                signals.append(getattr(signal, name))
        return signals

    def install(self):
        """Start catching the stop signals. Does nothing outside the main thread."""
        for number in self.stop_signals():
            try:
                self.old_handlers[number] = signal.signal(number, self.handle)
            except ValueError:
                # signal.signal only works in the main thread.
                return
        self.nudger = SignalNudger(self)
        self.nudger.start()

    def restore(self):
        """Put the handlers back that were there before install()."""
        if self.nudger is not None:
            self.nudger.stop()
            self.nudger = None
        for number in self.old_handlers:
            signal.signal(number, self.old_handlers[number])
        self.old_handlers = {}

    def handle(self, number, frame):
        """Run when a stop signal arrives (see the module text for the rules)."""
        second_signal = self.requested
        self.requested = True
        self.exit_code = 128 + number
        if self.is_waiting or second_signal:
            raise GameInterrupted(128 + number)

    @contextmanager
    def waiting(self):
        """Mark the code inside `with` as waiting for the player."""
        self.is_waiting = True
        try:
            yield
        finally:
            self.is_waiting = False

    def stop_if_requested(self):
        """Leave now if a stop signal arrived earlier, before waiting for a key."""
        if self.requested:
            raise GameInterrupted(self.exit_code)

    def read_input(self, read_line, prompt):
        """Call read_line(prompt) while marked as waiting, and return what it returns."""
        with self.waiting():
            return read_line(prompt)


# What Windows tells a program when its console window is closed, or the
# user logs off or shuts down. (There is no SIGHUP on Windows.)
CTRL_CLOSE_EVENT = 2
CTRL_LOGOFF_EVENT = 5
CTRL_SHUTDOWN_EVENT = 6
CLOSING_EVENTS = (CTRL_CLOSE_EVENT, CTRL_LOGOFF_EVENT, CTRL_SHUTDOWN_EVENT)


def make_console_handler(save_now):
    """Return the function Windows calls when the console is closing.

    It saves and says "handled". Windows ends the program a moment after
    this function returns. It runs in another thread, which is why the
    AutoSaver has a lock. Other events (like Ctrl-C) are left to the normal
    signal handling: the function answers False.
    """
    def handler(event):
        """Save if the console is closing; return True if the event was handled."""
        if event in CLOSING_EVENTS:
            save_now()
            return True
        return False

    return handler


def install_windows_close_handler(save_now):
    """Ask Windows to call `save_now` when the console window is closed.

    Returns an object the caller must keep alive for as long as the game
    runs (Python would otherwise throw the handler away), or None when this
    is not Windows or the handler could not be installed. Not being able to
    install it is not an error: the game also saves after every line.
    """
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        handler_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.DWORD)
        c_handler = handler_type(make_console_handler(save_now))
        if not ctypes.windll.kernel32.SetConsoleCtrlHandler(c_handler, True):
            return None
        return c_handler
    except (ImportError, AttributeError, OSError):
        return None
