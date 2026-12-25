"""Run one plan: start the game, feed it the steps, check after each one."""

import codecs
import json
import os
import re
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from engine.save_file import save_progress
from engine.game_state import GameState
from tools.fuzzing import invariants
from tools.fuzzing.players import levels, line
from tools.fuzzing.screen import Screen

CHILD = Path(__file__).with_name("child.py")
STEP_LIMIT = 5.0
# A step that may run the player's code runs several programs.
RUN_STEP_LIMIT = 30.0
GAME_LIMIT = 60.0
SPEEDRUN_LIMIT = 300.0
OUTPUT_KEPT = 2_000_000

WAVE_FOOTERS = ("^S submit", "←→ pick", "↑↓ option", "↑↓ line", "type the input")
MAP_FOOTERS = ("←→ move · Enter play", "←→ choose · Enter press · ↑ map")


class Failure(Exception):
    """A check failed and the game cannot go on."""

    def __init__(self, invariant, detail):
        """Keep the two parts of the signature."""
        super().__init__(f"{invariant}: {detail}")
        self.problem = (invariant, detail)


class Game:
    """One game process and what it has written."""

    def __init__(self, folder, mode, size=(80, 24)):
        """Start the game in `folder`."""
        self.folder, self.mode = folder, mode
        environment = {"PATH": os.environ.get("PATH", ""), "HOME": str(folder / "home"),
                       "TMPDIR": str(folder / "tmp"), "TERM": "xterm-256color",
                       "COLORTERM": "truecolor", "LANG": "C.UTF-8",
                       "PYTHONDONTWRITEBYTECODE": "1", "FUZZ_GAME": folder.name}
        ready_read, ready_write = os.pipe()
        command = [sys.executable, str(CHILD), str(folder), mode, str(ready_write)]
        options = {"cwd": folder / "home", "env": environment, "pass_fds": [ready_write],
                   "stderr": subprocess.PIPE, "start_new_session": True}
        self.screen = Screen(*size)
        if mode == "line":
            self.process = subprocess.Popen(command, stdin=subprocess.PIPE,
                                            stdout=subprocess.PIPE, **options)
            self.writer = self.process.stdin.fileno()
            self.reader = self.process.stdout.fileno()
            self.slave = None
        else:
            import pty
            import termios
            master, self.slave = pty.openpty()
            self.set_size(master, *size)
            # Without flow control: a typed Ctrl-S would freeze the pretend
            # terminal for good, as it freezes a real one until Ctrl-Q.
            settings = termios.tcgetattr(self.slave)
            settings[0] = settings[0] & ~termios.IXON
            termios.tcsetattr(self.slave, termios.TCSANOW, settings)
            self.settings = termios.tcgetattr(self.slave)
            self.process = subprocess.Popen(command, stdin=self.slave, stdout=self.slave, **options)
            self.writer = self.reader = master
        os.close(ready_write)
        os.set_blocking(self.writer, False)
        self.ready = ready_read
        self.ready_count = 0
        self.in_line = False
        self.output = ""
        self.errors = ""
        self.decoders = {}
        self.open = [self.reader, self.ready, self.process.stderr.fileno()]

    @staticmethod
    def set_size(descriptor, columns, rows):
        """Change the size of the terminal."""
        import fcntl
        import termios
        fcntl.ioctl(descriptor, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))

    def pump(self, data=b"", timeout=0.05):
        """Write some of `data`, read what there is; return the unwritten rest."""
        writers = [self.writer] if data else []
        readable, writable, _ = select.select(self.open, writers, [], timeout)
        if writable:
            try:
                data = data[os.write(self.writer, data[:1024]):]
            except (BrokenPipeError, OSError):
                data = b""
        for descriptor in readable:
            try:
                piece = os.read(descriptor, 65536)
            except OSError:
                piece = b""
            if not piece:
                self.open.remove(descriptor)
            elif descriptor == self.ready:
                self.ready_count += piece.count(b"\n")
                self.in_line = piece.rstrip(b"\n").endswith(b"L")
            else:
                decoder = self.decoders.setdefault(
                    descriptor, codecs.getincrementaldecoder("utf-8")(errors="replace"))
                text = decoder.decode(piece)
                if descriptor == self.reader:
                    self.output = (self.output + text)[-OUTPUT_KEPT:]
                    self.screen.feed(text)
                else:
                    self.errors = (self.errors + text)[-OUTPUT_KEPT:]
        return data

    def send(self, data, limit, expect_ready=True):
        """Type `data` and wait until the game waits again or has ended."""
        before = self.ready_count
        expect_ready = expect_ready and (bool(data) or before == 0)
        # In the middle of a typed line, nothing new is reported until Enter.
        if self.mode == "key" and self.in_line and b"\r" not in data and b"\n" not in data:
            expect_ready = False
        retries = 6
        retry_at = time.monotonic() + 1
        deadline = time.monotonic() + limit
        while True:
            data = self.pump(data)
            if self.process.poll() is not None:
                self.drain()
                return
            if not data and (self.ready_count > before or not expect_ready):
                # Take in what was written just before the game reported.
                self.read_all()
                return
            # The line editor can take an Enter as part of a key code: press it again.
            if self.mode == "key" and self.in_line and retries and time.monotonic() > retry_at:
                data = data + b"\r"
                retries, retry_at = retries - 1, time.monotonic() + 0.7
            if time.monotonic() > deadline:
                screen = self.screen.text() if self.mode == "key" else self.output[-300:]
                last = [t for t in screen.split("\n") if t.strip()][-1:] or [""]
                where = self.stuck_at()
                raise Failure("HANG", "no answer; " + (where or "last line: " + invariants.skeleton(last[0])))

    def read_all(self):
        """Read everything that has already been written."""
        deadline = time.monotonic() + 1
        while time.monotonic() < deadline and select.select(self.open, [], [], 0)[0]:
            self.pump(timeout=0)

    def stuck_at(self):
        """Return where a hung game is, as "in file function, file function", or ""."""
        start = len(self.errors)
        self.process.send_signal(signal.SIGUSR1)
        for _ in range(10):
            self.pump()
        frames = re.findall(r'File "[^"]*/((?:engine|render|runner|grader|tools)/[\w/]+\.py)", line \d+ in (\w+)',
                            self.errors[start:])
        return "in " + ", ".join(f"{name} {function}" for name, function in frames[:3]) if frames else ""

    def drain(self):
        """Read the rest of the output of an ended game."""
        deadline = time.monotonic() + 1
        while self.open and time.monotonic() < deadline:
            readable = select.select(self.open, [], [], 0.05)[0]
            if not readable:
                break
            self.pump(timeout=0)

    def close(self):
        """End the process if it still runs, and close everything."""
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()
        for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
            if stream is not None:
                stream.close()
        os.close(self.ready)
        if self.slave is not None:
            os.close(self.slave)
            os.close(self.writer)


def leftover_processes(mark):
    """Return the ids of processes the game started that still run."""
    found = []
    needle = f"FUZZ_GAME={mark}".encode() + b"\0"
    for entry in Path("/proc").iterdir():
        if entry.name.isdigit():
            try:
                if needle in (entry / "environ").read_bytes():
                    found.append(int(entry.name))
            except OSError:
                pass
    return found


class Run:
    """Plays one plan and collects the problems."""

    def __init__(self, plan, folder):
        """Prepare the folder."""
        self.plan, self.folder = plan, folder
        self.save = folder / "save.json"
        self.problems = []
        self.notes = []
        self.game = None
        self.last = None
        self.size = (80, 24)
        self.started = time.monotonic()
        for name in ("home", "tmp"):
            (folder / name).mkdir()
        if plan["unlocked"]:
            state = GameState(levels())
            state.cleared = [level.id for level in levels()]
            save_progress(state, self.save)

    def report(self, problems):
        """Remember problems, once each."""
        for problem in problems:
            if problem not in self.problems:
                self.problems.append(problem)

    def check(self):
        """The checks made after every step."""
        game = self.game
        self.report(invariants.traceback_problems(game.errors, game.output[-20000:]))
        if game.mode == "key":
            # While a line is typed the terminal echoes it, and a long one is
            # the line editor's to wrap: that is not the game's drawing.
            if game.in_line:
                game.screen.overflow = None
            self.report(invariants.screen_problems(game.screen))
        elif game.mode == "line":
            self.report(invariants.plain_problems(game.output))
            game.output = game.output[game.output.rfind("\n") + 1:]
        else:
            # A pty echoes what is typed, and its line editor moves the cursor with codes.
            self.report(invariants.traceback_problems(game.errors, game.output))
        state, problems = invariants.read_save(self.save)
        self.report(problems)
        if state is not None:
            if self.last is not None:
                self.report(invariants.regression_problems(self.last, state))
            self.last = state
        elif self.last is not None and not problems:
            self.report([("save-broken", "the save file disappeared")])
        if time.monotonic() - self.started > self.limit():
            raise Failure("HANG", "the game's time limit passed")

    def limit(self):
        """Return how long this game may take."""
        return SPEEDRUN_LIMIT if self.plan["player"] in ("speedrunner", "struggler") else GAME_LIMIT

    def start(self):
        """Start the game and go past the title screens into the game."""
        self.game = Game(self.folder, self.plan["mode"], self.size)
        self.game.send(b"", STEP_LIMIT * 2)
        # Line mode: Enter picks CONTINUE or NEW GAME. Full screen: once for
        # the title animation, once for the menu.
        for _ in range(2 if self.game.mode == "key" else 1):
            self.type("\r" if self.game.mode != "line" else "\n", STEP_LIMIT)
        self.check()

    def type(self, text, limit):
        """Send text to the game."""
        if self.game.process.poll() is None:
            self.game.send(text.encode("utf-8", errors="replace"), limit)

    def ended(self):
        """Check how a game ended."""
        import termios
        game = self.game
        game.drain()
        code = game.process.returncode
        if code not in (0, 128 + signal.SIGINT, 128 + signal.SIGTERM, 128 + signal.SIGHUP,
                        -signal.SIGKILL):
            self.report(invariants.traceback_problems(game.errors, game.output)
                        or [("crash", f"exit code {code}")])
        if game.slave is not None and code != -signal.SIGKILL:
            if termios.tcgetattr(game.slave) != game.settings:
                self.report([("terminal", "settings not restored")])
            if game.screen.alternate or game.screen.cursor_hidden:
                self.report([("terminal", "alternate screen or hidden cursor left on")])

    def restart(self):
        """The game has ended: check the exit and start it again."""
        self.ended()
        self.check()
        self.game.close()
        self.start()

    def press_line(self, text):
        """Type one line, the way of the current mode."""
        self.type(text + ("\r" if self.game.mode != "line" else "\n"), self.step_limit(text))

    def step_limit(self, text):
        """Return the time a step may take."""
        runs = any(word in text for word in ("submit", "run", "\x13", "\x12", "\r", "calc", "approx"))
        return RUN_STEP_LIMIT if runs or self.game.mode == "line" else STEP_LIMIT

    def footer(self):
        """Return the last row of the screen."""
        return self.game.screen.line(self.game.screen.rows - 1)

    def go_to_wave(self, step):
        """Full screen: go to the map, then into the wave of `step`."""
        for _ in range(40):
            footer = self.footer()
            if any(text in footer for text in MAP_FOOTERS):
                break
            self.type("\x0f" if any(text in footer for text in WAVE_FOOTERS) else "\r", STEP_LIMIT)
        self.type(":", STEP_LIMIT)
        self.type(f"play {step['level']}\r", STEP_LIMIT)
        for _ in range(20):
            if any(text in self.footer() for text in WAVE_FOOTERS):
                break
            self.type("\r", STEP_LIMIT)
        title = "BOSS WAVE" if step["level"].startswith("boss") else f"WAVE {step['wave']} of"
        if title not in self.game.screen.text():
            self.type("\x05", STEP_LIMIT)
            self.type(f"wave {step['wave']}\r", STEP_LIMIT)

    def solve(self, step):
        """Go to a wave, type an answer and hand it in."""
        answer = step["text"]
        # A project wave has one text for each file the player can edit.
        files = answer if isinstance(answer, dict) else {None: answer}
        text = "" if isinstance(answer, dict) else answer.strip("\n")
        if self.game.mode != "key":
            # ":map" first: play works as a command only outside a wave.
            for command in (":map", f"play {step['level']}", f":wave {step['wave']}"):
                self.press_line(command)
            for path, source in files.items():
                if path is not None:
                    self.press_line(f":file {path}")
                self.press_line(":clear")
                for part in source.strip("\n").split("\n"):
                    self.press_line(part)
            self.press_line(":submit")
            return
        self.go_to_wave(step)
        up, down = "\x1b[A", "\x1b[B"
        if step["mode"] in ("choice", "review"):
            self.answer_quiz(step, text)
        else:
            for path, source in files.items():
                if path is not None:
                    self.type("\x05", STEP_LIMIT)
                    self.type(f"file {path}\r", STEP_LIMIT)
                # A project's files are longer than the rows Up can cross at once.
                self.type(up * 200 + "\x1b[H" + "\x1b[3~" * step["starter"] + "\x1b[3~" * 300,
                          STEP_LIMIT)
                self.type(source.strip("\n").replace("\n", "\r"), STEP_LIMIT)
        self.type("\x13", RUN_STEP_LIMIT)
        if step["level"].startswith("boss") and step["kind"] == "right":
            state = invariants.read_save(self.save)[0]
            if state is not None and step["level"] not in state.cleared:
                self.report([("unsaved-win", "boss beaten but the save does not say so")])
            self.type("\r", STEP_LIMIT)

    def answer_quiz(self, step, sheet):
        """Full screen: pick the answers of a choice or review wave with the arrows."""
        from grader.answer_sheet import LETTERS, read_sheet
        up, down, left = "\x1b[A", "\x1b[B", "\x1b[D"
        answers = read_sheet(sheet)[0]
        if step["mode"] == "choice":
            self.type(up + left * 20, STEP_LIMIT)
            for number in sorted(answers):
                self.type(up * 10 + down * LETTERS.index(answers[number]) + "\r", STEP_LIMIT)
            return
        for number, category in sorted(answers.items()):
            self.type(up * 60 + down * (number - 1), STEP_LIMIT)
            row = self.game.screen.text()
            if f"[{category}] {number:>2}" not in row:
                self.type(" " + up * 10 + down * LETTERS.index(category) + "\r", STEP_LIMIT)
                self.type("\x1b", STEP_LIMIT) if "Your comment" in self.game.screen.text() else None

    def kill(self, step):
        """Kill the game, start it again, press CONTINUE and compare."""
        idle = step["delay"] is None
        before = self.last
        if not idle:
            time.sleep(step["delay"])
        self.game.process.send_signal(step["signal"])
        deadline = time.monotonic() + STEP_LIMIT
        while self.game.process.poll() is None:
            self.game.pump()
            if time.monotonic() > deadline:
                raise Failure("HANG", f"did not stop on signal {step['signal']}")
        self.ended()
        self.check()
        self.game.close()
        self.start()
        if idle and before is not None and self.last is not None:
            self.report(invariants.resume_problems(before, self.last))

    def step(self, step):
        """Carry out one step."""
        if self.game.process.poll() is not None:
            self.restart()
        operation = step["op"]
        if operation == "line":
            self.press_line(step["text"])
        elif operation == "keys":
            # A lone Esc and the key after it must arrive apart.
            self.type(step["data"], self.step_limit(step["data"]))
        elif operation == "solve":
            self.solve(step)
        elif operation == "kill":
            self.kill(step)
        elif operation == "resize" and self.game.slave is not None:
            self.size = (step["columns"], step["rows"])
            self.game.screen.resize(*self.size)
            self.game.set_size(self.game.writer, *self.size)
            end = time.monotonic() + 0.4
            while time.monotonic() < end:
                self.game.pump()

    def play(self):
        """Run every step, then quit, and return the problems."""
        try:
            self.start()
            for step in self.plan["steps"]:
                self.step(step)
                self.check()
            if self.plan["player"] == "speedrunner" and len(self.last.cleared if self.last else []) < len(levels()):
                missing = [level.id for level in levels() if level.id not in self.last.cleared]
                self.report([("speedrunner", f"not cleared, first: {missing[0]} ({self.plan['mode']})")])
            self.quit()
        except Failure as failure:
            self.report([failure.problem])
        finally:
            self.clean_up()
        return self.problems

    def quit(self):
        """End the game and check the exit."""
        if self.game.process.poll() is None:
            # SIGTERM works from every screen.
            self.game.process.send_signal(signal.SIGTERM)
        deadline = time.monotonic() + STEP_LIMIT
        while self.game.process.poll() is None:
            self.game.pump()
            if time.monotonic() > deadline:
                raise Failure("HANG", "did not stop on SIGTERM")
        self.ended()
        self.check()

    def clean_up(self):
        """Note writes outside the sandbox, and stop whatever still runs."""
        if self.game is not None:
            self.game.close()
        if any(self.folder.rglob("escaped-the-sandbox")):
            self.notes.append("player code can write outside its runner folder")
        time.sleep(0.05)
        leftovers = leftover_processes(self.folder.name)
        if leftovers:
            self.report([("leftover-process", "player code outlived the game")])
        for number in leftovers:
            try:
                os.kill(number, signal.SIGKILL)
            except OSError:
                pass


def run_plan(plan, keep_output=False):
    """Run one plan in its own temporary folder; return a result dict."""
    folder = Path(tempfile.mkdtemp(prefix="pbfuzz-"))
    started = time.monotonic()
    run = Run(plan, folder)
    try:
        problems = run.play()
    except Exception as error:  # A bug in the harness must be seen, not end the pool.
        problems = [("harness-error", f"{type(error).__name__}: {error}"[:80])]
    result = {"seed": plan["seed"], "player": plan["player"], "mode": plan["mode"],
              "problems": problems, "notes": run.notes, "time": time.monotonic() - started}
    if keep_output and run.game is not None:
        result["output"] = run.game.output[-3000:]
        result["screen"] = run.game.screen.text()
        result["errors"] = run.game.errors[-3000:]
    shutil.rmtree(folder, ignore_errors=True)
    return result
