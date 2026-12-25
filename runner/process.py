"""Run a player's code in a separate Python process.

The game never runs player code inside itself. Each program runs as its own
process, in its own temporary folder, with:

- a time limit, so a loop that never ends cannot freeze the game;
- fake input, so a program that calls input() can be tested without anyone
  typing;
- its output captured, so the grader can compare it with what was expected.

A wave's data files are copied into that folder, and what the program writes
there is read back. The folder is only a throwaway working folder.

This protects the game against mistakes like infinite loops and crashes. It
is not a security sandbox: players run their own code on their own machine.
"""

import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import uuid
from pathlib import Path

# How many seconds a program may run before it is stopped.
DEFAULT_TIME_LIMIT = 2.0

# How many characters of output are kept. A program that prints in a loop
# that never ends could print millions of lines; the rest is cut off.
MAX_OUTPUT_CHARACTERS = 100_000

# How long to wait for the last output after the program has been stopped.
READ_WAIT_SECONDS = 0.5

# Every program gets this environment variable, so that the processes it
# starts can be found again and stopped.
RUN_MARK = "PYTHON_BYTES_RUN"

# The file name the player's code gets when only one file is run.
MAIN_FILE = "main.py"


# The program that starts a project. -I keeps the program's folder off the
# import path, so this puts it first. Its first argument says what to start.
LAUNCHER = """
import os, runpy, sys
sys.path.insert(0, os.getcwd())
how, target = sys.argv[1], sys.argv[2]
if how == "unittest":
    sys.argv = ["unittest", target]
    runpy.run_module("unittest", run_name="__main__", alter_sys=True)
else:
    sys.argv = [target]
    runpy.run_path(os.path.abspath(target), run_name="__main__")
"""

# A traceback line that names one of the project's own files.
PROJECT_PLACE = re.compile(r'File "([^"<]+\.py)", line (\d+)')


class Project:
    """A program of several files.

    Attributes:
        files: {path: text} of the files the player can edit.
        locked: {path: text} of the read-only files. They are written last,
            so nothing the player has can replace them.
    """

    def __init__(self, files, locked=None):
        """Remember the two groups of files."""
        self.files = dict(files)
        self.locked = dict(locked or {})

    def all_files(self):
        """Return every file of the program; a read-only file always wins."""
        files = dict(self.files)
        files.update(self.locked)
        return files


class RunResult:
    """What happened when a program ran.

    Attributes:
        stdout: everything the program printed.
        stderr: the error messages it wrote, for example a traceback.
        exit_code: 0 when the program ended normally, another number when it
            crashed, or None when it was stopped by the time limit.
        timed_out: True if the program was stopped by the time limit.
        output_cut: True if stdout or stderr was too long and was cut off.
        written: {name: text} of the files the program made or changed.
    """

    def __init__(self, stdout, stderr, exit_code, timed_out=False, output_cut=False,
                 written=None):
        """Remember every part of the result."""
        self.stdout = stdout
        self.stderr = stderr
        self.exit_code = exit_code
        self.timed_out = timed_out
        self.output_cut = output_cut
        self.written = written or {}
        # The paths of a project's files; empty for a single-file program.
        self.project_paths = []

    def error_place(self):
        """Return (path, line) of the last project file in the traceback, or None."""
        found = None
        for match in PROJECT_PLACE.finditer(self.stderr):
            path = match.group(1).replace("\\", "/")
            if path in self.project_paths:
                found = (path, int(match.group(2)))
        return found

    def finished_cleanly(self):
        """Return True if the program ended by itself, without an error."""
        return not self.timed_out and self.exit_code == 0

    def error_line(self):
        """Return the last line of the error message, or "" if there was no error.

        The last line of a Python traceback names the error, for example
        "NameError: name 'SNEK' is not defined", which is what a player needs
        to see first.
        """
        if self.exit_code == 0 or self.exit_code is None:
            return ""
        lines = self.stderr.strip().splitlines()
        if not lines:
            return ""
        return lines[-1]


    def error_line_number(self):
        """Return the line of the player's code where the error happened, or None.

        It is the last "File "main.py", line N" in the traceback.
        """
        found = None
        for match in re.finditer(r'File "(?:main|player)\.py", line (\d+)', self.stderr):
            found = int(match.group(1))
        return found


def cut_output(text):
    """Return `text` cut to MAX_OUTPUT_CHARACTERS, and whether it was cut."""
    if len(text) <= MAX_OUTPUT_CHARACTERS:
        return text, False
    return text[:MAX_OUTPUT_CHARACTERS], True


def shorten_paths(text, folder):
    """Remove the temporary folder's path from `text`.

    A traceback then says File "main.py" instead of a long path like
    File "/tmp/tmpab12cd/main.py", which means nothing to the player.
    """
    # macOS reaches the temporary folder through a link, so a traceback may name
    # the real path (/private/var/...). It is the longer one, so it goes first.
    for path in (os.path.realpath(folder), str(folder)):
        text = text.replace(path + "/", "").replace(path + "\\", "")
    return text


def read_written(folder, code_files, data):
    """Return {name: text} of the files in `folder` that the program made or changed.

    `code_files` are left out, and so are the `data` files left as they were.
    Folders are not looked into, and a long file is cut.
    """
    written = {}
    for path in sorted(folder.iterdir()):
        if path.name in code_files or path.is_symlink() or not path.is_file():
            continue
        with open(path, encoding="utf-8", errors="replace") as written_file:
            text = written_file.read(MAX_OUTPUT_CHARACTERS)
        if data.get(path.name) != text:
            written[path.name] = text
    return written


def stop_everything(process, mark):
    """Stop `process` and every process it started.

    On Linux and macOS they share a process group. A program can leave the
    group; on Linux it is then found by the mark in its environment.
    """
    if os.name == "nt":
        process.kill()
        return
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    needle = f"{RUN_MARK}={mark}".encode()
    for entry in Path("/proc").glob("[0-9]*/environ"):
        try:
            if needle in entry.read_bytes():
                os.kill(int(entry.parent.name), signal.SIGKILL)
        except OSError:
            pass


def start_marked(command, **options):
    """Start a process in a group of its own; return (process, mark) for stop_everything."""
    mark = uuid.uuid4().hex
    environment = dict(os.environ)
    environment[RUN_MARK] = mark
    if os.name != "nt":
        options["process_group"] = 0
    return subprocess.Popen(command, env=environment, **options), mark


def keep_start(stream, pieces):
    """Read `stream` to its end, keeping only as much of its start as will be shown."""
    room = 4 * MAX_OUTPUT_CHARACTERS + 4
    for piece in iter(lambda: stream.read1(65536), b""):
        if room > 0:
            pieces.append(piece[:room])
            room = room - len(piece)


def decoded(pieces):
    """Return the collected bytes as text with ordinary line endings."""
    text = b"".join(pieces).decode("utf-8", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def run_and_capture(command, folder, stdin_text, time_limit):
    """Run `command` in `folder`; return (stdout, stderr, exit code or None if it took too long).

    When it returns, nothing the command started is still running.
    """
    with tempfile.TemporaryFile() as stdin_file:
        stdin_file.write(stdin_text.encode("utf-8", errors="replace"))
        stdin_file.seek(0)
        process, mark = start_marked(command, cwd=folder, stdin=stdin_file,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    outputs = [[], []]
    readers = []
    for stream, pieces in zip((process.stdout, process.stderr), outputs):
        reader = threading.Thread(target=keep_start, args=(stream, pieces), daemon=True)
        reader.start()
        readers.append(reader)
    try:
        exit_code = process.wait(time_limit)
    except subprocess.TimeoutExpired:
        exit_code = None
    finally:
        stop_everything(process, mark)
        process.wait()
        for reader, stream in zip(readers, (process.stdout, process.stderr)):
            reader.join(READ_WAIT_SECONDS)
            if not reader.is_alive():
                stream.close()
    return decoded(outputs[0]), decoded(outputs[1]), exit_code


def run_files(files, main_file, stdin_text="", time_limit=DEFAULT_TIME_LIMIT, data=None,
              locked=(), launch=None):
    """Write `files` into a new temporary folder, run `main_file` there, return a RunResult.

    `files` is a dict from file name to the file's text, for example
    {"main.py": 'print("HI")'}. `stdin_text` is sent to the program as if
    it were typed. `data` is a dict of data files, copied in the same way.
    The folder is deleted afterwards.

    A name may hold a folder, as in "lab/robot.py". The files named in
    `locked` are made read-only. `launch` is ("run" or "unittest", file) to
    start the program through LAUNCHER, so that its files can import each other.
    """
    data = data or {}
    with tempfile.TemporaryDirectory() as folder_name:
        folder = Path(folder_name)
        for name in data:
            (folder / name).write_text(data[name], encoding="utf-8")
        for name in files:
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(files[name], encoding="utf-8")
        for name in locked:
            (folder / name).chmod(0o444)

        # -I (isolated mode): the program does not see the game's folder or
        # the player's environment variables.
        # -X utf8: the program reads and writes UTF-8 on every system.
        command = [sys.executable, "-I", "-X", "utf8", main_file]
        if launch is not None:
            command = [sys.executable, "-I", "-B", "-X", "utf8", "-c", LAUNCHER, *launch]
        stdout, stderr, exit_code = run_and_capture(command, folder, stdin_text, time_limit)
        timed_out = exit_code is None

        stdout, stdout_cut = cut_output(stdout)
        stderr, stderr_cut = cut_output(shorten_paths(stderr, folder))
        return RunResult(stdout, stderr, exit_code, timed_out, stdout_cut or stderr_cut,
                         read_written(folder, files, data))


def run_code(code, stdin_text="", time_limit=DEFAULT_TIME_LIMIT, data=None):
    """Run one piece of code as main.py and return a RunResult."""
    if isinstance(code, Project):
        return run_project(code, stdin_text, time_limit, data)
    return run_files({MAIN_FILE: code}, MAIN_FILE, stdin_text, time_limit, data)


def run_project(project, stdin_text="", time_limit=DEFAULT_TIME_LIMIT, data=None,
                launch=("run", MAIN_FILE), extra=None):
    """Run a Project and return a RunResult.

    `launch` says what to start (see run_files). `extra` holds files of the
    grader's own, added to the program's folder.
    """
    files = project.all_files()
    files.update(extra or {})
    result = run_files(files, launch[1], stdin_text, time_limit, data,
                       locked=project.locked, launch=launch)
    result.project_paths = list(project.all_files())
    return result
