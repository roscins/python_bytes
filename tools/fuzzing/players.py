"""The simulated players. Each turns a seed into a list of steps (plain dicts).

Steps: {"op": "line", "text"}, {"op": "keys", "data"}, {"op": "solve",
"level", "wave", "kind"}, {"op": "resize", "columns", "rows"},
{"op": "kill", "signal", "delay"}. A list of steps can be cut down and
replayed, which is how a failure is shrunk.
"""

import random
import re
import signal

from engine.level_pack import load_levels
from engine.__main__ import LEVELS_FOLDER
from grader.answer_sheet import LETTERS, write_sheet

PLAYERS = ["speedrunner", "struggler", "chaos", "quitter", "explorer", "resizer"]

# Mutated code containing any of these is thrown away (the kernel would refuse
# the damage anyway, see landlock.py).
FORBIDDEN = re.compile(r"\b(os|shutil|subprocess|remove|unlink|rmtree|rmdir|rename|eval|exec)\b"
                       r"|__|\.\.|~|['\"]/|pathlib|importlib")

# Reviewed by hand. None deletes, moves or overwrites anything.
HOSTILE = [
    "while True:\n    pass",
    "while True:\n    print('Q' * 1000)",
    "print('Q' * 10**6)",
    "def f():\n    f()\nf()",
    "x = input()\ny = input()",
    "import subprocess, sys\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'])",
    "import subprocess, sys\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'],"
    " stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)",
    "open('../escaped-the-sandbox', 'x').close()",
    "print('\\x1b[2J\\x1b[31mQQQ')",
    "raise SystemExit(3)",
    "exit()",
    "print('🐍' * 200)",
    "print('Q\\tQ' * 60)",
    "raise ValueError('Q' * 500)",
]

ODD_TEXT = ["", " ", "\t\t", "Z" * 10000, "🐍🔥" * 100, "日本語のテキスト" * 12, "é̂̃" * 50, "\x1b[A\x1b[B",
            "\x1b[31mred", "\x01\x02\x0b\x0c", "((((((((", '"""', "if True:", "submit", "hint 99",
            "a" * 79, "a" * 80, "a" * 81, "-1", "0", "quit now"]

COMMANDS = ["help", "map", "stats", "play", "play 1-1", "play 9-9", "play boss-1", "hint", "hint 2",
            "submit", "where", "show", "undo", "clear", "edit 1", "edit 0 x", "ins 1", "ins 999 x",
            "del 1", "del -1", "wave 2", "wave 0", "run", "cancel", "explain print(1)", "memory",
            "calc 2**10**6", "calc 1/0", "calc (", "approx 0.1+0.2", "approx 10**400",
            'read "ABC" [0:2]', "read", "nonsense", "x = 1", "for i in range(3):", "print(x)"]

KEYS = ["\x1b[A", "\x1b[B", "\x1b[C", "\x1b[D", "\x1b[H", "\x1b[F", "\x1b[3~", "\x1b[5~", "\x1b[6~",
        "\x1b[Z", "\x1bOP", "\x1b[15~", "\x1b[24~", "\x1b", "\x1b[", "\x1b[999;999Z", "\r", "\t",
        "\x7f", "\x08", " "]
CONTROL_KEYS = [chr(n) for n in range(1, 27) if n not in (3, 4, 13)]

_levels = []


def levels():
    """Return the game's levels, loaded once."""
    if not _levels:
        _levels.extend(load_levels(LEVELS_FOLDER))
    return _levels


def solution(wave):
    """Return the text that passes a wave."""
    if wave.mode == "choice":
        answers = {}
        for number, question in enumerate(wave.questions, start=1):
            answers[number] = question["answer"]
        return write_sheet(answers)
    if wave.mode == "review":
        marks = {fault["line"]: fault["category"] for fault in wave.faults}
        return write_sheet(marks, {})
    if wave.mode in ("predict", "written"):
        return wave.answer
    return wave.reference


def mutate(text, rng):
    """Return `text` slightly broken, or "" if the result would not be safe to run.

    For a project, {path: text}, one of the files is broken.
    """
    if isinstance(text, dict):
        path = rng.choice(sorted(text))
        broken = mutate(text[path], rng)
        return dict(text, **{path: broken}) if broken else ""
    lines = text.strip("\n").split("\n")
    how = rng.choice(["delete", "swap", "quotes", "number"])
    if how == "swap" and len(lines) > 1:
        first, second = rng.sample(range(len(lines)), 2)
        lines[first], lines[second] = lines[second], lines[first]
    result = "\n".join(lines)
    if how == "delete" and result:
        spot = rng.randrange(len(result))
        result = result[:spot] + result[spot + 1:]
    elif how == "quotes":
        result = result.replace('"', "").replace("'", "")
    elif how == "number":
        result = re.sub(r"\d+", lambda m: str(int(m.group()) + rng.choice([-1, 1])), result, count=1)
    return "" if FORBIDDEN.search(result) else result


def line(text):
    """Return a step that types one line."""
    return {"op": "line", "text": text}


def keys(data):
    """Return a step that presses keys."""
    return {"op": "keys", "data": data}


def answer(level, number, text=None, kind="right"):
    """Return the step that goes to a wave, types `text` (default: the solution) and hands it in."""
    wave = level.waves[number - 1]
    if text is None:
        text = solution(wave)
    starter = wave.starter or ""
    if isinstance(starter, dict):
        longest = max(len(source) for source in starter.values())
    else:
        longest = len(starter)
    return {"op": "solve", "level": level.id, "wave": number, "text": text, "kind": kind,
            "mode": wave.mode or "", "starter": longest + 10}


def speedrunner(rng, mode):
    """Every level and boss, straight through."""
    steps = []
    for level in levels():
        for number in range(1, len(level.waves) + 1):
            steps.append(answer(level, number))
    return steps


def struggler(rng, mode):
    """Wrong answers first, hints, and then the solution."""
    steps = []
    for level in levels()[:rng.randint(1, 8)]:
        for number, wave in enumerate(level.waves, start=1):
            for _ in range(rng.randint(0, 3)):
                wrong = rng.choice([wave.wrong, mutate(solution(wave), rng)])
                if wave.mode in ("choice", "review"):
                    wrong = wave.wrong
                # A project's own wrong solution is level content: safe to run.
                if wrong and (isinstance(wrong, dict) or not FORBIDDEN.search(wrong)):
                    steps.append(answer(level, number, wrong, "wrong"))
            if rng.random() < 0.5:
                steps.append(line(":hint") if mode != "key" else keys("\x14\x1b[C\r"))
            steps.append(answer(level, number))
    return steps


def random_text(rng):
    """Return one line of nonsense."""
    pick = rng.random()
    if pick < 0.4:
        return rng.choice(ODD_TEXT)
    if pick < 0.6:
        return "".join(chr(rng.randrange(32, 0x2FFF)) for _ in range(rng.randint(1, 120)))
    return "".join(rng.choice("abcxyz=()[]:'\"#+-*/ 0123") for _ in range(rng.randint(1, 60)))


def chaos(rng, mode):
    """Random keys, commands and hostile programs."""
    steps = []
    if mode == "key":
        steps.append(keys("\r\r"))
    for _ in range(rng.randint(20, 80)):
        pick = rng.random()
        if pick < 0.12:
            program = rng.choice(HOSTILE).split("\n")
            if mode == "key":
                steps.append(keys("\r".join(program)))
                steps.append(keys(rng.choice(["\x13", "\x12"])))
            else:
                steps.append(line(":clear"))
                steps.extend(line(part) for part in program)
                steps.append(line(rng.choice([":run", ":submit", ":run"])))
        elif mode == "key":
            if pick < 0.6:
                steps.append(keys("".join(rng.choice(KEYS + CONTROL_KEYS)
                                          for _ in range(rng.randint(1, 6)))))
            elif pick < 0.8:
                steps.append(keys(random_text(rng)))
            elif pick < 0.99:
                command = rng.choice(COMMANDS)
                steps.append(keys(rng.choice([":", "\x05"]) + command + "\r"))
            else:
                steps.append(keys(rng.choice(["\x03", "\x04"])))
        else:
            if pick < 0.6:
                steps.append(line(rng.choice(["", ":", ":"]) + rng.choice(COMMANDS)))
            else:
                steps.append(line(random_text(rng)))
    return steps


def quitter(rng, mode):
    """Plays a few levels and is killed now and then."""
    steps = []
    for level in levels()[:rng.randint(2, 4)]:
        for number in range(1, len(level.waves) + 1):
            if rng.random() < 0.3:
                wrong = level.waves[number - 1].wrong
                steps.append(answer(level, number, wrong, "wrong"))
            steps.append(answer(level, number))
    for _ in range(rng.randint(1, 5)):
        number = rng.choice([signal.SIGTERM, signal.SIGHUP, signal.SIGKILL])
        delay = rng.choice([None, None, rng.random() * 0.3])
        steps.insert(rng.randint(1, len(steps)),
                     {"op": "kill", "signal": int(number), "delay": delay})
    return steps


def explorer(rng, mode):
    """Walks everywhere (on a save where every level is already open)."""
    steps = []
    everything = levels()
    for _ in range(rng.randint(15, 30)):
        level = rng.choice(everything)
        number = rng.randint(1, len(level.waves))
        if mode == "key":
            steps.append(keys("\x0f" if rng.random() < 0.5 else "\r"))
            steps.append(keys(":" + rng.choice([f"play {level.id}", "stats", "help"]) + "\r"))
            steps.append(keys("\r\r\r"))
            steps.append(keys(rng.choice(["\x07", f"\x05wave {number}\r", "\x05restart level\r\x1b[C\r",
                                          "\x05restart wave\r\x1b[C\r", "\x05stats\r", "\x05memory\r",
                                          "\x05explain print(1)\r", '\x05read "ABC"\r', "\x12",
                                          "\x14\r", "\x0f", "\x1b[C\x1b[C\x1b[B\r"])))
        else:
            steps.append(line(rng.choice(["", ":"]) + f"play {level.id}"))
            steps.append(line(f":wave {number}"))
            for _ in range(rng.randint(1, 4)):
                steps.append(line(rng.choice(["", ":"]) + rng.choice(COMMANDS)))
    return steps


def resizer(rng, mode):
    """Plays while the window changes size."""
    steps = chaos(rng, mode) if rng.random() < 0.5 else quitter(rng, mode)
    steps = [step for step in steps if step["op"] != "kill"]
    sizes = [(80, 24), (100, 40), (200, 60), (79, 24), (80, 23), (40, 10), (1, 1), (80, 24)]
    for _ in range(rng.randint(3, 10)):
        columns, rows = rng.choice(sizes)
        spot = rng.randint(1, len(steps))
        steps.insert(spot, {"op": "resize", "columns": columns, "rows": rows})
    steps.append({"op": "resize", "columns": 80, "rows": 24})
    return steps


def plan(seed, key_mode_possible=True):
    """Return everything seed `seed` stands for: player, mode, starting save and steps."""
    rng = random.Random(seed)
    player = rng.choice(PLAYERS)
    mode = rng.choice(["line", "key"])
    if player == "resizer":
        mode = "key"
    elif player == "explorer" and rng.random() < 0.25:
        mode = "ptyplain"
    if not key_mode_possible:
        mode = "line"
        if player == "resizer":
            player = "chaos"
    steps = globals()[player](rng, "line" if mode == "ptyplain" else mode)
    return {"seed": seed, "player": player, "mode": mode, "unlocked": player == "explorer",
            "steps": steps}
