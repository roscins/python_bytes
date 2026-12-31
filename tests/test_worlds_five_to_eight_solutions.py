"""Worlds 5-8: valid alternative solutions pass and typical mistakes fail.

Each case starts from a wave's reference solution and rewrites parts of it,
so the table shows only what differs.
"""

import unittest
from pathlib import Path

from engine.level_pack import load_level
from grader.wave_grader import grade_wave

LEVELS_FOLDER = Path(__file__).resolve().parent.parent / "levels"
FILL, BUILD, DEBUG, REVIEW, BOSS = 0, 1, 2, 3, 0


def load_worlds():
    """Return the levels of Worlds 5 to 8, by id."""
    levels = {}
    for world in range(5, 9):
        for path in LEVELS_FOLDER.glob(f"w{world}/*/level.toml"):
            level = load_level(path)
            levels[level.id] = level
    return levels


LEVELS = load_worlds()

# (level, wave, what it is, [(old, new), ...]); project waves add the file name.
VALID = [
    ("5-1", FILL, "single quotes", [('== "__main__"', "== '__main__'")]),
    ("5-1", BUILD, "guard written the other way round",
     [('__name__ == "__main__"', '"__main__" == __name__', "main.py")]),
    ("5-2", FILL, "+= written in full",
     [("self.lifted += kilos", "self.lifted = self.lifted + kilos")]),
    ("5-2", BUILD, "early return and a while loop",
     [("""        if self.battery >= steps:
            self.position += steps
            self.battery -= steps""", """        if steps > self.battery:
            return
        self.position += steps
        self.battery -= steps"""),
      ("for number in range(spares):\n", "while spares > 0:\n    spares -= 1\n")]),
    ("5-3", FILL, "two comparisons", [("if 0 <= value <= 100:", "if value >= 0 and value <= 100:")]),
    ("5-3", BUILD, "chained comparisons",
     [("if value < 0 or value > 100:", "if not 0 <= value <= 100:")]),
    ("5-3", DEBUG, "two comparisons", [("if 0 <= value <= 10:", "if value >= 0 and value <= 10:")]),
    ("5-4", BUILD, "shorter __radd__ and a list comprehension",
     [("""        if other == 0:
            return self
        return self + other""", """        return self if other == 0 else self + other"""),
      ("""robots = []
for x, y in zip(xs, ys):
    robots.append(Vector2D(x, y))""", "robots = [Vector2D(x, y) for x, y in zip(xs, ys)]")]),
    ("5-4", DEBUG, "longer __lt__",
     [("return (self.x, self.y) < (other.x, other.y)",
       "if self.x == other.x:\n            return self.y < other.y\n        return self.x < other.x")]),
    ("5-5", BUILD, "import collections and count in __len__",
     [("from collections import deque", "import collections"),
      ("self.items = deque()", "self.items = collections.deque()"),
      ("return len(list(iter(self)))",
       "total = 0\n        for value in self:\n            total += 1\n        return total")]),
    ("5-5", DEBUG, "import collections",
     [("from collections import deque", "import collections"),
      ("self.items = deque()", "self.items = collections.deque()")]),
    ("boss-5", BOSS, "import collections",
     [("from collections import deque", "import collections", "robot/parts.py"),
      ("self.items = deque()", "self.items = collections.deque()", "robot/parts.py")]),
    ("6-1", DEBUG, "call the parent by name",
     [("super().__init__(battery)", "Robot.__init__(self, battery)")]),
    ("6-2", DEBUG, "read next to angle",
     [("    def read(self) -> int:\n        return tilt_raw",
       "    def angle(self) -> int:\n        return tilt_raw\n\n"
       "    def read(self) -> int:\n        return self.angle()")]),
    ("6-3", BUILD, "__exit__ returns nothing",
     [('print("Belt stopped")\n        return False', 'print("Belt stopped")')]),
    ("6-3", DEBUG, "__exit__ returns nothing",
     [('print("stop")\n        return False', 'print("stop")')]),
    ("6-4", FILL, "look the mode up by name", [("Mode(current)", "Mode[current.upper()]")]),
    ("6-4", BUILD, "if instead of get",
     [("state = TABLE.get((state, event), state)",
       "if (state, event) in TABLE:\n            state = TABLE[(state, event)]")]),
    ("6-4", BUILD, "nested table",
     [('TABLE = {\n    (Mode.IDLE, "start"): Mode.RUNNING,\n    (Mode.IDLE, "fail"): Mode.FAULT,\n    (Mode.RUNNING, "pause"): Mode.PAUSED,\n    (Mode.RUNNING, "stop"): Mode.IDLE,\n    (Mode.RUNNING, "fail"): Mode.FAULT,\n    (Mode.PAUSED, "resume"): Mode.RUNNING,\n    (Mode.PAUSED, "stop"): Mode.IDLE,\n    (Mode.PAUSED, "fail"): Mode.FAULT,\n    (Mode.FAULT, "reset"): Mode.IDLE,\n}\n',
       'TABLE = {\n    Mode.IDLE: {"start": Mode.RUNNING, "fail": Mode.FAULT},\n    Mode.RUNNING: {"pause": Mode.PAUSED, "stop": Mode.IDLE, "fail": Mode.FAULT},\n    Mode.PAUSED: {"resume": Mode.RUNNING, "stop": Mode.IDLE, "fail": Mode.FAULT},\n    Mode.FAULT: {"reset": Mode.IDLE},\n}\n'),
      ("TABLE.get((state, event), state)", "TABLE[state].get(event, state)")]),
    ("6-4", DEBUG, "catch-all last case", [("case Mode.PAUSED:", "case _:")]),
    ("6-5", BUILD, "integral written in full",
     [("self.integral += error * dt", "self.integral = self.integral + error * dt")]),
    ("6-5", DEBUG, "integral written in full",
     [("self.integral += error * dt", "self.integral = self.integral + error * dt")]),
    ("boss-6", BOSS, "except tuple of faults",
     [("if isinstance(error, LineFault):", "if error is not None and isinstance(error, LineFault):",
       "plant/faults.py")]),
    ("7-1", BUILD, "comprehension for the slots",
     [("slots = [bank] * robots", "slots = [bank for number in range(robots)]")]),
    ("7-2", BUILD, "join with format",
     [('return f"{name} {args} loud={loud} {kwargs}"',
       'return "{} {} loud={} {}".format(name, args, loud, kwargs)')]),
    ("7-3", BUILD, "def-free total with a named start",
     [("functools.reduce(lambda result, value: result + value, readings, 0)",
       "functools.reduce(lambda a, b: a + b, readings, 0)")]),
    ("7-4", BUILD, "a counter with another name",
     [("count = 0", "total = 0"), ("nonlocal count", "nonlocal total"),
      ("count += 1", "total += 1"), ("{count}", "{total}")]),
    ("7-5", BUILD, "lru_cache with maxsize", [("@lru_cache\n", "@lru_cache(maxsize=None)\n")]),
    ("boss-7", BOSS, "state kept in one list",
     [("return [x, y, charge]", "return list((x, y, charge))", "panel/core.py")]),
    ("8-1", BUILD, "string field names",
     [('["sensor", "room", "value"], defaults', '"sensor room value", defaults')]),
    ("8-2", BUILD, "name the slice test differently",
     [("if isinstance(key, slice):", "if type(key) is slice:", "main.py")]),
    ("8-3", BUILD, "a named stream",
     [("return list(islice(count(100, 5), start, stop))",
       "stream = count(100, 5)\n    return list(islice(stream, start, stop))", "main.py")]),
    ("8-4", BUILD, "a different loop name",
     [("for text in self.readings:\n            yield int(text)",
       "for reading in self.readings:\n            yield int(reading)")]),
    ("8-5", BUILD, "cls.registry and hasattr",
     [("Robot.registry[cls.__name__] = cls", "cls.registry[cls.__name__] = cls", "main.py"),
      ('return getattr(obj, field, "missing")',
       'if hasattr(obj, field):\n        return getattr(obj, field)\n    return "missing"', "main.py")]),
    ("boss-8", BOSS, "space separated field names",
     [('["sensor", "tick", "value"]', '"sensor tick value"', "stream/records.py")]),
]

WRONG = [
    ("5-1", FILL, "no guard value", [('== "__main__"', '== "main.py"')]),
    ("5-1", BUILD, "no main guard",
     [('if __name__ == "__main__":\n    main()', "main()", "main.py")]),
    ("5-2", FILL, "label kept on the class", [("self.label = label", "Arm.label = label")]),
    ("5-2", BUILD, "move ignores the battery", [("if self.battery >= steps:", "if True:")]),
    ("5-3", BUILD, "setters unchecked, messages printed by hand",
     [("if value < 0 or value > 100:", "if value > 100:")]),
    ("5-3", BUILD, "no setter check at all, faked output",
     [('raise ValueError("bad speed")', "return")]),
    ("5-4", BUILD, "__radd__ drops the first robot", [("return self\n", "return other\n")]),
    ("5-5", BUILD, "a list inside LinkedList",
     [("self.head = None\n", "self.head = None\n        self.values = []\n")]),
    ("5-5", BUILD, "a list instead of a deque",
     [("self.items = deque()", "self.items = []"), ("self.items.popleft()", "self.items.pop(0)")]),
    ("5-5", DEBUG, "len still off", [("return len(self.items)", "return len(self.items) - 1")]),
    ("boss-5", BOSS, "a list instead of a deque",
     [("self.items = deque()", "self.items = []", "robot/parts.py"),
      ("self.items.popleft()", "self.items.pop(0)", "robot/parts.py")]),
    ("6-1", DEBUG, "the parent never runs", [("super().__init__(battery)", "self.battery = 70")]),
    ("6-2", DEBUG, "the controller is changed",
     [("print(device.read())", "if True:\n        print(device.read())")]),
    ("6-3", FILL, "logged as a warning", [("logging.error", "logging.warning")]),
    ("6-3", DEBUG, "family kept apart, both caught",
     [("class MotorFault(ConveyorFault):", "class MotorFault(Exception):"),
      ("except ConveyorFault as fault:", "except (ConveyorFault, MotorFault) as fault:")]),
    ("6-4", BUILD, "states that are not objects",
     [("return Running()\n        return super", 'return "RUNNING"\n        return super')]),
    ("6-4", BUILD, "no table",
     [("state = TABLE.get((state, event), state)", "state = TABLE.get((state, event), state)\n"
       "TABLE = None\n\n\ndef unused(events):\n    \"\"\"Unused.\"\"\"\n    for event in events:\n"
       "        state = event")]),
    ("6-5", BUILD, "integral without dt", [("error * dt", "error")]),
    ("boss-6", BOSS, "every error swallowed",
     [("return True\n        return False", "return True\n        return True", "plant/faults.py")]),
    ("7-1", BUILD, "shallow copy", [("copy.deepcopy(bank)", "list(bank)")]),
    ("7-2", BUILD, "loud can be positional", [("*args, loud=False", "loud=False, *args")]),
    ("7-3", BUILD, "no start for reduce", [("readings, 0)", "readings)")]),
    ("7-4", BUILD, "one count for all",
     [("def make_reader(port):", "count = 0\n\ndef make_reader(port):"),
      ('    """Build a reader for one port."""\n    count = 0\n',
       '    """Build a reader for one port."""\n'),
      ("nonlocal count", "global count")]),
    ("7-5", BUILD, "no wraps on the logger",
     [('        @wraps(func)\n        def wrapper(*args, **kwargs):\n            """Log',
       '        def wrapper(*args, **kwargs):\n            """Log')]),
    ("boss-7", BOSS, "late binding scalers",
     [("return [make_scaler(factor) for factor in factors]",
       "return [lambda value: value * factor for factor in factors]", "panel/instruments.py")]),
    ("8-1", BUILD, "the count is not raised", [("station.count += 1", "station.count = 1")]),
    ("8-2", BUILD, "a slice gives a list",
     [("return PartsRack(self.parts[key])", "return self.parts[key]", "main.py")]),
    ("8-3", FILL, "one shared iterator",
     [("return ReadingsIterator(self.values)", "return iter(self.values)")]),
    ("8-4", BUILD, "a list is built, not a stream",
     [("for text in self.readings:\n            yield int(text)",
       "return iter([int(text) for text in self.readings])")]),
    ("8-5", BUILD, "tag returns nothing",
     [("cls.tagged = True\n    return cls", "cls.tagged = True", "main.py")]),
    ("boss-8", BOSS, "the source is read whole first",
     [("for line in lines:", "for line in list(lines):", "stream/pipeline.py")]),
]

REVIEW_SHEETS = {
    "6-5": "11: a\n14: b\n20: c\n24: d\n",
    "7-5": "6: a\n12: b\n18: c\n19: d\n",
    "8-5": "2: a\n8: b\n18: c\n23: d\n",
}


def rewrite(code, old, new, what):
    """Return `code` with `old` replaced; fail loudly if it is not there."""
    if old not in code:
        raise AssertionError(f"{what}: {old!r} is not in the reference")
    return code.replace(old, new)


def solution(wave, changes, what):
    """Return the reference of `wave` with every change made."""
    code = dict(wave.reference) if wave.is_project() else wave.reference
    for change in changes:
        if wave.is_project():
            old, new, name = change
            code[name] = rewrite(code[name], old, new, what)
        else:
            old, new = change
            code = rewrite(code, old, new, what)
    return code


def grade_case(level_id, index, what, changes):
    """Grade one rewritten solution."""
    wave = LEVELS[level_id].waves[index]
    return grade_wave(wave, solution(wave, changes, f"{level_id} {what}"))


class SolutionTest(unittest.TestCase):
    """Grading accepts other correct code and rejects common mistakes."""

    def test_valid_alternatives_pass(self):
        """A different but correct solution is not punished."""
        for level_id, index, what, changes in VALID:
            with self.subTest(level=level_id, wave=index + 1, what=what):
                result = grade_case(level_id, index, what, changes)
                failed = [f"{c.name}: {c.message}" for c in result.checks if not c.passed]
                self.assertEqual(failed, [])

    def test_records_written_as_the_story_shows_get_full_quality(self):
        """Reading = namedtuple("Reading", ...) is how 8-1 teaches it, so it keeps the naming rule."""
        changes = [
            ('class Reading(namedtuple("Reading", ["sensor", "room", "value"], defaults=[0.0])):\n'
             '    """One sensor report: sensor, room and value."""\n',
             'Reading = namedtuple("Reading", ["sensor", "room", "value"], defaults=[0.0])\n'),
            ('class Alert(namedtuple("Alert", Reading._fields + ("level",))):\n'
             '    """A report with a level added."""\n',
             'Alert = namedtuple("Alert", Reading._fields + ("level",))\n'),
        ]
        result = grade_case("8-1", BUILD, "plain named tuples", changes)
        self.assertTrue(result.all_passed())
        self.assertEqual(result.quality_share(), 1.0)

    def test_typical_mistakes_fail(self):
        """A common mistake does not clear the wave."""
        for level_id, index, what, changes in WRONG:
            with self.subTest(level=level_id, wave=index + 1, what=what):
                self.assertFalse(grade_case(level_id, index, what, changes).all_passed())

    def test_every_level_is_covered(self):
        """Each level and boss of Worlds 5-8 has a valid and a wrong case."""
        for cases in (VALID, WRONG):
            covered = {case[0] for case in cases}
            self.assertEqual(sorted(set(LEVELS) - covered), [])

    def test_review_practice_before_the_bosses(self):
        """The review waves before Bosses 6, 7 and 8 pass with every fault marked."""
        for level_id, sheet in REVIEW_SHEETS.items():
            with self.subTest(level=level_id):
                self.assertTrue(grade_wave(LEVELS[level_id].waves[REVIEW], sheet).all_passed())


if __name__ == "__main__":
    unittest.main()
