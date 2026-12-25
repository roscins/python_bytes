"""Start one game for the fuzzer:  python child.py FOLDER MODE READY_FD

It runs the real run_game. The only additions: writes are locked to FOLDER,
memory is limited, and each time the game waits for input a line is written
to READY_FD, so the fuzzer never has to guess with sleeps.
"""

import faulthandler
import os
import resource
import signal
import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

from tools.fuzzing.landlock import restrict_writes  # noqa: E402

MEMORY_LIMIT = 2 * 1024 ** 3
FILE_LIMIT = 64 * 1024 ** 2


def main():
    """Set the limits up, then play until the game ends."""
    folder, mode, ready = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))
    resource.setrlimit(resource.RLIMIT_FSIZE, (FILE_LIMIT, FILE_LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    restrict_writes(folder)
    # For a game that hangs: the fuzzer asks where it is stuck.
    faulthandler.register(signal.SIGUSR1, all_threads=False)
    if mode != "line":
        import fcntl
        import termios
        fcntl.ioctl(0, termios.TIOCSCTTY, 0)
    return play(folder, mode, ready)


def play(folder, mode, ready):
    """Run the game, reporting on the `ready` pipe each time it waits."""
    import engine.__main__ as game
    from engine.key_display import KeyDisplay
    from engine.keys import PosixKeyboard
    from engine.terminal import enable_line_editing, supports_truecolor, terminal_size

    def report(what=b"K\n"):
        """Say that the game is waiting: for a key (K) or for a typed line (L)."""
        os.write(ready, what)

    # Whether the keyboard has said it waits, since the last key or typed line.
    waiting = {"announced": False}

    def read_line(prompt=""):
        """input(), announced."""
        sys.stdout.write(prompt)
        sys.stdout.flush()
        report(b"L\n")
        waiting["announced"] = False
        return input()

    class ReportingKeyboard(PosixKeyboard):
        """The real keyboard, which announces when there is nothing left to read."""

        def read_character(self, timeout):
            """Announce once before waiting."""
            if timeout != 0 and not waiting["announced"] and not self.ready(0):
                waiting["announced"] = True
                report()
            character = super().read_character(timeout)
            if character is not None:
                waiting["announced"] = False
            return character

    def make_display(state):
        """Like make_real_display, with no animation delays."""
        return KeyDisplay(state, game.default_write, ReportingKeyboard(), size=terminal_size,
                          sleep=lambda seconds: None, truecolor=supports_truecolor(),
                          delay=0, type_delay=0)

    if mode != "line":
        enable_line_editing()
    return game.run_game(save_path=folder / "save.json", workspace_root=folder / "workspace",
                         read_line=read_line, plain=mode != "key", pause=lambda seconds: None,
                         display_factory=make_display if mode == "key" else None)


if __name__ == "__main__":
    sys.exit(main())
