"""What the panel under the editor says after Submit or Run, and where the error is."""

import re

from engine.data_files import written_lines
from engine.fill import is_filling
from engine.friendly import PLAYER_FILES, friendly_for_source, friendly_timeout
from engine.results_screen import CROSS, TICK, results_text
from engine.scoring import GUESSES_BEFORE_REVEAL
from render.grid_path import path_lines
from render.ansi import clean
from render.compare_view import first_difference
from render.editor_view import Mark
from runner.process import DEFAULT_TIME_LIMIT, PROJECT_PLACE, Project, run_code

GREY = "\x1b[90m"
RESET = "\x1b[0m"

# The width of the text inside the panel.
PANEL_TEXT_WIDTH = 74

TRACEBACK_PLACE = re.compile(r'^\s*File "([^"]+)", line (\d+)')


def column_of(error_text, code):
    """Return the column (from 0) a traceback points at with ^, or None if it does not say."""
    lines = error_text.splitlines()
    source = code.splitlines()
    found = None
    for index in range(len(lines)):
        place = TRACEBACK_PLACE.match(lines[index])
        if place is None or place.group(1).replace("\\", "/").split("/")[-1] not in PLAYER_FILES:
            continue
        found = None
        number = int(place.group(2))
        if index + 2 >= len(lines) or not 1 <= number <= len(source):
            continue
        under = lines[index + 2]
        if "^" not in under or under.strip(" ^~") != "":
            continue
        # Python shows the line without its own indentation, after 4 spaces.
        indent = len(source[number - 1]) - len(source[number - 1].lstrip())
        found = max(0, under.index("^") - 4 + indent)
    return found


def syntax_error_of(code):
    """Return Python's traceback-like text for a syntax error in `code`, or ""."""
    try:
        compile(code, "main.py", "exec")
    except SyntaxError as error:
        return f'File "main.py", line {error.lineno or 1}\n{type(error).__name__}: {error.msg}'
    return ""


def column_of_syntax_error(code):
    """Return the column (from 0) of the syntax error in `code`, or None."""
    try:
        compile(code, "main.py", "exec")
    except SyntaxError as error:
        if error.offset:
            return error.offset - 1
    return None


def grey_lines(text):
    """Return `text` as grey lines that fit in the panel."""
    lines = []
    for start in range(0, len(text), PANEL_TEXT_WIDTH):
        lines.append(f"{GREY}{text[start:start + PANEL_TEXT_WIDTH]}{RESET}")
    return lines


def explain_error(error_text, code):
    """Return (panel lines, Mark or None) for a traceback or a syntax error."""
    error = friendly_for_source(error_text, code)
    lines = [error.headline] + grey_lines(error.detail)
    if error.line is None:
        return lines, None
    if syntax_error_of(code):
        column = column_of_syntax_error(code)
    else:
        column = column_of(error_text, code)
    return lines, Mark(error.line - 1, column)


def explain_project_error(error_text, files):
    """Return (panel lines, Mark or None) for an error in a project.

    The Mark's `path` says which file it is in. A file Python cannot read is
    reported first; otherwise the last project file of the traceback is.
    """
    for path, source in files.items():
        broken = syntax_error_of(source)
        if broken:
            lines, mark = explain_error(broken, source)
            return name_file(lines, mark, path)
    found = None
    for match in PROJECT_PLACE.finditer(error_text):
        if match.group(1).replace("\\", "/") in files:
            found = match
    last = (error_text.strip().splitlines() or [""])[-1]
    if found is None:
        return [last], None
    path = found.group(1).replace("\\", "/")
    lines, mark = explain_error(f'File "main.py", line {found.group(2)}\n{last}', files[path])
    return name_file(lines, mark, path)


def name_file(lines, mark, path):
    """Return the explanation with the file's name in front, and the mark in that file."""
    if mark is not None:
        mark.path = path
    return [f"In {path}:"] + lines, mark


def error_text_of(result, code):
    """Return the error to explain for a graded wave: a syntax error, or a crash, or ""."""
    broken = syntax_error_of(code)
    if broken:
        return broken
    for check in result.checks:
        if check.error_text:
            return check.error_text
    return ""


def wrong_answer_mark(wave, answer):
    """Return the Mark on the first wrong line of a predicted output, or None."""
    expected = [line.rstrip() for line in wave.answer.rstrip("\n").split("\n")]
    typed = [line.rstrip() for line in answer.rstrip("\n").split("\n")]
    difference = first_difference(expected, typed)
    if difference is None:
        return None
    return Mark(min(difference[0], len(typed) - 1))


def crash_of(wave, submission, result):
    """Return (the traceback to mark in the editor or "", the files of a project or None)."""
    error_text = ""
    if wave.is_project():
        files = wave.as_project(submission.code).all_files()
        broken = any(syntax_error_of(source) for source in files.values())
        for check in result.checks:
            error_text = error_text or check.error_text
        # A failed assert in the tests is not a place in the player's code.
        if "AssertionError" in error_text and not broken:
            error_text = ""
        if broken:
            error_text = error_text or "SyntaxError"
        return error_text, files
    if wave.mode is None and not is_filling(wave, submission.code):
        error_text = error_text_of(result, submission.code)
    return error_text, None


def self_check_lines(wave):
    """Return the model answer of a written wave and the questions to ask about your own."""
    lines = ["", "A model answer:", *wave.answer.strip().split("\n"), "", "Check your own note:"]
    lines.extend(f"  Does it say this? {item['point']}" for item in wave.rubric)
    return lines


def what_snek_shows(wave):
    """Return what the player gets to see after the last wrong guess of this wave."""
    if wave.mode == "predict":
        return "the output"
    return "the answer"


def guesses_left_text(wave, progress, number):
    """Return how many wrong guesses are left before the game shows the answer."""
    left = GUESSES_BEFORE_REVEAL - progress.wave_attempts[number - 1]
    return f"Wrong guesses left before Snek shows {what_snek_shows(wave)}: {left}"


def verdict_line(wave, result, progress, number):
    """Return the first line of the panel: passed, or what to do now."""
    if result.all_passed():
        return f"{TICK} Wave {number} passed!"
    if progress.revealed[number - 1]:
        return f"Wave {number} is done: Snek shows {what_snek_shows(wave)} below."
    if wave.counts_guesses():
        return "Not yet. " + guesses_left_text(wave, progress, number)
    return "Not yet. Fix it and press Ctrl-S again. Ctrl-T buys a hint."


def submit_report(level, submission, reward, progress):
    """Return (panel lines, Mark or None) for a graded wave of a normal level."""
    wave = submission.wave
    result = submission.result
    mark = None
    lines = []
    # The first two lines are the heading, which the panel's title replaces.
    full = results_text(level, [submission], [], reward)[len(f"LEVEL {level.id} · RESULTS\n\n"):]
    error_text, files = crash_of(wave, submission, result)
    if error_text:
        if wave.is_project():
            lines, mark = explain_project_error(error_text, files)
        else:
            lines, mark = explain_error(error_text, submission.code)
        lines.append(f"{result.passed_count()}/{result.test_count()} tests passed {CROSS}")
        for check in result.checks:
            if not check.passed:
                lines.append(f"  {CROSS} {check.name}")
    else:
        lines = full.split("\n")
        if wave.mode == "predict" and not result.all_passed():
            mark = wrong_answer_mark(wave, submission.code)
    if wave.mode == "written" and result.all_passed():
        lines = lines + self_check_lines(wave)
    if wave.grid and result.all_passed():
        lines = lines + ["", "The route on the floor:", *path_lines(wave.grid, wave.path, True)]
    lines.insert(0, verdict_line(wave, result, progress, submission.number))
    return lines, mark


def run_report(code, stdin_text="", data=None):
    """Run `code` without grading; return (panel lines, Mark or None)."""
    result = run_code(code, stdin_text, data=data)
    lines = []
    mark = None
    if result.stdout.strip() != "":
        lines = clean(result.stdout.rstrip("\n")).split("\n")
    elif result.finished_cleanly():
        lines = ["(no output)"]
    lines.extend(written_lines(result.written))
    if result.timed_out:
        lines.append(friendly_timeout(DEFAULT_TIME_LIMIT).headline)
    elif result.exit_code != 0:
        if isinstance(code, Project):
            explained, mark = explain_project_error(result.stderr, code.all_files())
        else:
            explained, mark = explain_error(syntax_error_of(code) or result.stderr, code)
        lines = lines + explained
    return lines, mark
