"""Exam mode: timed "what does this print?" and multiple-choice questions.

The questions come from the predict and choice waves of the worlds the
player has finished, and from levels/exam.toml. No code is run, and nothing is
saved or scored.
"""

import random
import time
import tomllib
from pathlib import Path

from grader.answer_sheet import LETTERS
from grader.checks import normalise_output
from render.ansi import visible_length
from render.panel import wrap_lines
from render.screen import WIDTH
from render.world_map import WORLD_NAMES

QUESTION_COUNT = 10
EXAM_SECONDS = 600
# A question longer than this does not fit on the full screen.
MOST_LINES = 17
QUESTION_WIDTH = 76
# What stands between a question and the typed answer.
OUTPUT_INSTRUCTION = "Type the output. An empty line ends it."
LETTER_INSTRUCTION = "Type a letter."
BANK_FILE = Path(__file__).resolve().parent.parent / "levels" / "exam.toml"


class Question:
    """One exam question.

    Attributes:
        world: the world it comes from, which is its topic.
        text: the question, with its code and options.
        answer: the right output, or the right letter.
        typed_output: True if the answer is a program's output, of any number of lines.
    """

    def __init__(self, world, text, answer, typed_output):
        """Remember the parts of the question."""
        self.world = world
        self.text = text
        self.answer = answer
        self.typed_output = typed_output

    def is_right(self, typed):
        """Return True if the typed answer is right."""
        if self.typed_output:
            return normalise_output(typed) == normalise_output(self.answer)
        return typed.strip().lower() == self.answer.lower()


def numbered(code):
    """Return the lines of `code`, numbered."""
    return [f"{number:>3} | {line}" for number, line in enumerate(code.strip("\n").split("\n"), 1)]


def questions_of(level):
    """Return the exam questions of one level."""
    found = []
    for wave in level.waves:
        if wave.mode == "predict":
            lines = ["What does this program print?"] + numbered(wave.code)
            found.append(Question(level.world, "\n".join(lines), wave.answer, True))
        for item in wave.questions:
            lines = [item["ask"].strip()]
            if "code" in item:
                lines = lines + numbered(item["code"])
            lines = lines + [f"  {letter}  {option}" for letter, option in zip(LETTERS, item["options"])]
            text = "\n".join(wrap_lines(lines, QUESTION_WIDTH))
            found.append(Question(level.world, text, item["answer"], False))
    return [question for question in found if len(question.text.split("\n")) <= MOST_LINES]


def load_bank(path=BANK_FILE):
    """Return the extra questions of the bank file, as dicts."""
    with open(path, "rb") as bank_file:
        return tomllib.load(bank_file)["question"]


def bank_question(item, world):
    """Turn one entry of the bank into a Question of `world`."""
    code = numbered(item["code"])
    if item["kind"] == "predict":
        lines = ["What does this program print?"] + code
    elif item["kind"] == "trace":
        lines = [f"Trace: each time line {item['line']} has run, what is",
                 f"  {item['watch']}  ?  One value per line, as Python shows it."] + code
    else:
        options = [f"  {letter}  {option}" for letter, option in zip(LETTERS, item["options"])]
        lines = [item["ask"]] + code + options
    text = "\n".join(wrap_lines(lines, QUESTION_WIDTH))
    return Question(world, text, item["answer"], item["kind"] != "explain")


def finished_worlds(levels, cleared):
    """Return the numbers of the worlds whose levels are all cleared."""
    worlds = {level.world for level in levels}
    return {world for world in worlds
            if all(level.id in cleared for level in levels if level.world == world)}


def build_pool(levels, cleared):
    """Return every question the player may be asked.

    These are from finished worlds; before the first world is finished, from
    the cleared levels.
    """
    worlds = finished_worlds(levels, cleared)
    bank = load_bank()
    pool = []
    for level in levels:
        if level.world in worlds or (not worlds and level.id in cleared):
            pool.extend(questions_of(level))
            pool.extend(bank_question(item, level.world)
                        for item in bank if item["level"] == level.id)
    return pool


def result_text(asked, right, seconds_used):
    """Return the result screen: a score for each topic and the total.

    `asked` are the questions of the exam, `right` those answered correctly.
    """
    lines = ["EXAM RESULT", ""]
    for world in sorted({question.world for question in asked}):
        total = sum(1 for question in asked if question.world == world)
        good = sum(1 for question in right if question.world == world)
        lines.append(f"  World {world:<2} {WORLD_NAMES.get(world, ''):<20} {good}/{total}")
    share = round(100 * len(right) / len(asked))
    minutes, seconds = divmod(int(seconds_used), 60)
    lines.extend(["", f"  Total {len(right)}/{len(asked)} ({share} %) in {minutes}:{seconds:02d}"])
    return "\n".join(lines)


def ask_question(question, heading, ask, redraw=True):
    """Show one question and return what the player typed as the answer.

    An output is typed line by line and ends with an empty line. With
    redraw=False (the plain mode) the question is shown once, and `ask` gets
    "" for the lines after the first.
    """
    screen = f"{heading}\n\n{question.text}"
    if not question.typed_output:
        return ask(f"{screen}\n{LETTER_INSTRUCTION}")
    typed = []
    while True:
        shown = f"{screen}\n{OUTPUT_INSTRUCTION}\n" + "\n".join(typed[-3:])
        line = ask(shown if redraw or not typed else "")
        if line == "":
            return "\n".join(typed)
        typed.append(line)


def fit_screen(screen, height):
    """Return (body lines, status, footer) of a question screen on the full screen.

    A screen taller than the body, or with an answer line wider than the
    window, keeps only the question there. The heading
    and the instruction move to the status line, and the typed lines to the
    line under it, so that nothing is cut off.
    """
    lines = screen.split("\n")
    while lines and not lines[-1]:
        lines.pop()
    if len(lines) <= height and all(visible_length(line) <= WIDTH for line in lines):
        return lines, "", ""
    for number in range(len(lines) - 1, 1, -1):
        if lines[number] in (OUTPUT_INSTRUCTION, LETTER_INSTRUCTION):
            status = f"{lines[0]} · {lines[number]}"
            typed = lines[number + 1:]
            footer = ""
            if typed:
                footer = "Typed: " + " / ".join(typed)
            # A long answer shows its end, which is what was typed last.
            if len(footer) > QUESTION_WIDTH:
                footer = "Typed: ..." + footer[-(QUESTION_WIDTH - 10):]
            return lines[2:number], status, footer
    return lines, "", ""


def run_exam(pool, ask, show, rng=None, clock=time.monotonic, timed=True, redraw=True):
    """Hold one exam and show its result.

    `ask(text)` shows a screen and returns the typed line; `show(text)` shows
    a screen. Ctrl-D ends the exam early. Questions not answered in time count
    as wrong. With timed=False (accessible mode) there is no time limit.
    """
    rng = rng or random.Random()
    asked = rng.sample(pool, min(QUESTION_COUNT, len(pool)))
    right = []
    started = clock()
    for number, question in enumerate(asked, start=1):
        left = EXAM_SECONDS - (clock() - started)
        if timed and left <= 0:
            break
        heading = f"Question {number} of {len(asked)}"
        if timed:
            heading = heading + f" · {int(left // 60)}:{int(left % 60):02d} left"
        try:
            typed = ask_question(question, heading, ask, redraw)
        except EOFError:
            break
        # An answer that arrives after the time is up does not count.
        in_time = not timed or clock() - started <= EXAM_SECONDS
        if in_time and question.is_right(typed):
            right.append(question)
    seconds_used = clock() - started
    if timed:
        seconds_used = min(seconds_used, EXAM_SECONDS)
    show(result_text(asked, right, seconds_used))
