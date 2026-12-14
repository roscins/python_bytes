"""Failures the fuzzer found (tools/fuzz.py): a crash, a lost boss win, processes left running."""

import time
import unittest
from pathlib import Path

from runner.process import run_code
from runner.repl import ReplSession
from tests.test_wave_screen import LEVELS, make_screen

# A program that starts another one, which writes a file a second later.
STARTS_ANOTHER = """
import subprocess, sys
later = "import time; time.sleep(1); open({path!r}, 'x').close()"
subprocess.Popen([sys.executable, "-c", later]{options})
"""


class SmallWindowTest(unittest.TestCase):
    """The window is made very small while a wave is open."""

    def test_drawing_does_not_crash(self):
        screen, _, terminal, _ = make_screen()
        screen.panel = None
        for rows in (23, 10, 6, 1):
            terminal.size = lambda rows=rows: (80, rows)
            screen.display.size = terminal.size
            screen.draw()


class BossWinTest(unittest.TestCase):
    """The win is saved before the game waits for Enter on the boss's last picture."""

    def test_saved_before_the_animation(self):
        boss = next(level for level in LEVELS if level.id == "boss-1")
        screen, state, _, _ = make_screen("boss-1")
        events = []
        screen.save = lambda: events.append(("save", "boss-1" in state.cleared))
        screen.display.play = lambda frames, wait=True: events.append(("play", wait))
        screen.editor.lines = boss.waves[0].reference.strip().split("\n")
        screen.sync()
        screen.do("Submit")
        self.assertEqual(events[:2], [("save", True), ("play", True)])


@unittest.skipUnless(Path("/proc").is_dir(), "uses Linux process handling")
class LeftoverProcessTest(unittest.TestCase):
    """What player code starts is stopped with it."""

    def check(self, options):
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "still-running")
            started = time.monotonic()
            run_code(STARTS_ANOTHER.format(path=path, options=options))
            self.assertLess(time.monotonic() - started, 1)
            time.sleep(1.5)
            self.assertFalse(Path(path).exists())

    def test_child_holding_the_output(self):
        self.check("")

    def test_child_in_a_session_of_its_own(self):
        self.check(", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True")

    def test_quick_console(self):
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "still-running")
            console = ReplSession()
            console.run(STARTS_ANOTHER.format(path=path, options=""), whole_program=True)
            console.close()
            time.sleep(1.5)
            self.assertFalse(Path(path).exists())


if __name__ == "__main__":
    unittest.main()
