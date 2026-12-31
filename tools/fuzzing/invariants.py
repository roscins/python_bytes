"""The checks. Each returns (invariant, detail) pairs; an empty list means all is well."""

import json
import re

from engine.game_state import GameState
from engine.save_file import load_progress
from engine.screens import CONTINUE_PROMPT
from tools.fuzzing.players import levels

PLAIN_WIDTH = 80
# Every prompt of the line mode. A pipe does not echo the typed line and its
# Enter, so the next text starts on the prompt's row.
PROMPTS = "|".join([r"> ", r"\.\.\. ", r"input \d+ > ", r" *\d+ \| ", re.escape(CONTINUE_PROMPT),
                    re.escape("Press Enter to go back. "),
                    re.escape("Type yes to start a new game: ")])
# A traceback that names one of the game's own files.
GAME_FRAME = re.compile(r'File "[^"\n]*/((?:engine|render|runner|grader|tools)/[\w/]+\.py|play\.py)",'
                        r' line \d+, in (\w+)')


def traceback_problems(errors, output):
    """Find a Python traceback that belongs to the game, not to the player's code."""
    for text, always in ((errors, True), (output, False)):
        start = text.find("Traceback (most recent call last)")
        if start < 0:
            continue
        part = text[start:]
        frames = [m for m in GAME_FRAME.finditer(part) if "tools/fuzzing/child" not in m.group(1)]
        if not frames and not always:
            continue
        where = f"{frames[-1].group(1)} {frames[-1].group(2)}" if frames else "unknown frame"
        kinds = re.findall(r"^([A-Za-z_][\w.]*(?:Error|Exception|Interrupt|Exit))\b", part, re.MULTILINE)
        return [("traceback", f"{kinds[-1] if kinds else '?'} in {where}")]
    return []


def plain_problems(output):
    """Check --plain output: no escape codes, and the game's own lines fit 80 columns."""
    problems = []
    if "\x1b" in output:
        found = re.search(r".{0,20}\x1b.{0,12}", output)
        problems.append(("escape-in-plain", repr(found.group(0) if found else "\\x1b")))
    for text in output.split("\n"):
        # A terminal shows only what follows the last carriage return.
        text = text.rstrip("\r").split("\r")[-1]
        # Prompts have no newline, so they are glued to what follows.
        text = re.sub(rf"^(?:{PROMPTS})+(?=.{{0,80}}$)", "", text)
        if len(text) <= PLAIN_WIDTH:
            continue
        players = re.search(r"Q{20}|Z{20}|🐍{10}|a{40}", text) or not text.isascii()
        boxed = re.match(r"\s*(\d+ \||\||\+-)", text)
        if not players:
            problems.append(("width", "game text: " + skeleton(text)))
        elif boxed:
            problems.append(("panel", "player text runs out of its listing or box"))
    return problems[:3]


def screen_problems(screen):
    """Check a full screen: nothing past column 80 and no broken box."""
    problems = []
    if screen.overflow is not None:
        problems.append(("width", "screen row past column 80: " + skeleton(screen.overflow)))
        screen.overflow = None
    if screen.alternate and screen.columns >= 80 and screen.rows >= 24:
        for row in screen.broken_boxes()[:1]:
            problems.append(("panel", "broken box border: " + skeleton(row)))
    return problems


def skeleton(text):
    """Shorten a line to a pattern, so that alike failures group together."""
    text = re.sub(r"\d+", "N", text.strip())
    text = re.sub(r"(.)\1{3,}", r"\1*", text)
    return text[:50]


def read_save(path):
    """Return (the save as a GameState or None if there is none, problems)."""
    if not path.exists():
        return None, []
    state = GameState(levels())
    try:
        json.loads(path.read_text(encoding="utf-8"))
        load_progress(state, path)
    except (ValueError, OSError) as error:
        return None, [("save-broken", type(error).__name__ + ": " + skeleton(str(error).split(": ", 1)[-1]))]
    return state, []


def regression_problems(before, after):
    """Progress in `after` must include all progress in `before`."""
    lost = []
    if set(before.cleared) - set(after.cleared):
        lost.append("cleared levels")
    if after.xp < before.xp:
        lost.append("xp")
    for level_id, progress in before.progress.items():
        new = after.progress.get(level_id)
        now = [0.0] * len(progress.wave_best) if new is None else new.wave_best
        if any(b < a for a, b in zip(progress.wave_best, now)):
            lost.append("wave scores")
            break
    return [("progress-went-back", ", ".join(lost))] if lost else []


def resume_problems(before, after):
    """After a kill and CONTINUE: same level, wave and code."""
    for name in ("current_level", "current_wave", "coding", "buffers"):
        if getattr(before, name) != getattr(after, name):
            return [("resume", f"{name} changed after kill and CONTINUE")]
    return []
