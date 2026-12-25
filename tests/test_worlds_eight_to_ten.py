"""Worlds 8 to 10: typical mistakes must fail, and other right solutions must pass.

Each case takes the reference solution of one wave and changes a part of it.
The level checker already runs one reference and one wrong solution per wave;
these are the extra solutions found when the three worlds were reviewed.
"""

import inspect
import unittest

from engine.level_pack import load_levels
from engine.level_screen import boss_intro_text, wave_screen_text
from grader.checks import normalise_output, run_check
from grader.wave_grader import grade_wave

LEVELS = {level.id: level for level in load_levels("levels")}

FILL_IN = 0
BUILD = 1
BOSS = 0

# Take every job that still fits; {jobs} says in which order they are tried.
GREEDY_BODY = '''    total = 0
    for hours, value in {jobs}:
        if hours <= capacity:
            capacity -= hours
            total += value
    return total'''

BY_VALUE = GREEDY_BODY.format(jobs="sorted(jobs, key=lambda job: -job[1])")
IN_ORDER = GREEDY_BODY.format(jobs="jobs")

TABLE_BODY = '''    table = [0] * (capacity + 1)
    for hours, value in jobs:
        for room in range(capacity, hours - 1, -1):
            table[room] = max(table[room], table[room - hours] + value)
    return table[capacity]'''

INSERTION_SORT = '''# Not a merge sort
left = [7, 3, 9]
right = [8, 1]
def merge_sort(values):
    """Sort by insertion."""
    result = list(values)
    for i in range(1, len(result)):
        item = result[i]
        j = i - 1
        while j >= 0 and result[j] > item:
            result[j + 1] = result[j]
            j = j - 1
        result[j + 1] = item
    return result
print(merge_sort(left + right))
'''

BUILT_IN_SORT = '''# Python does the work
left = [7, 3, 9]
right = [8, 1]
def merge_sort(values):
    """Sort with the built-in."""
    return sorted(values)
print(merge_sort(left + right))
'''

LIST_COMPREHENSION_MERGE = '''# Merge sort that copies with a list comprehension
left = [7, 3, 9]
right = [8, 1]
def merge_sort(values):
    """Sort both halves and merge them."""
    if len(values) < 2:
        return [value for value in values]
    half = len(values) // 2
    first = merge_sort(values[:half])
    second = merge_sort(values[half:])
    merged = []
    i = j = 0
    while i < len(first) and j < len(second):
        if first[i] <= second[j]:
            merged.append(first[i])
            i += 1
        else:
            merged.append(second[j])
            j += 1
    return merged + first[i:] + second[j:]
print(merge_sort(left + right))
'''

SETTLED_ON_POP = '''# Dijkstra that fixes a cost when the node leaves the heap
import heapq
start = "A"
graph = {"A": [("B", 4), ("C", 1)], "B": [("D", 1)], "C": [("B", 2), ("D", 5)], "D": []}
def costs(graph, start):
    """Return the cheapest cost to each node."""
    best = {}
    queue = [(0, start)]
    while queue:
        cost, node = heapq.heappop(queue)
        if node in best:
            continue
        best[node] = cost
        for other, weight in graph[node]:
            heapq.heappush(queue, (cost + weight, other))
    return best
print(sorted(costs(graph, start).items()))
'''


class SolutionCase(unittest.TestCase):
    """Helpers that grade a changed reference solution."""

    def changed(self, level_id, wave_index, old, new, path=None):
        """Return the reference of a wave with `old` replaced by `new` (in file `path`)."""
        reference = LEVELS[level_id].waves[wave_index].reference
        if path is None:
            self.assertIn(old, reference)
            return reference.replace(old, new)
        files = dict(reference)
        self.assertIn(old, files[path])
        files[path] = files[path].replace(old, new)
        return files

    def assert_passes(self, level_id, wave_index, solution):
        """The solution must pass every check of the wave."""
        result = grade_wave(LEVELS[level_id].waves[wave_index], solution)
        self.assertEqual([check.name for check in result.checks if not check.passed], [])

    def assert_fails(self, level_id, wave_index, solution):
        """The solution must fail at least one check of the wave."""
        result = grade_wave(LEVELS[level_id].waves[wave_index], solution)
        self.assertFalse(result.all_passed())


class WorldEightTest(SolutionCase):
    """Data Streams."""

    def test_records_level_boundary(self):
        """8-1: exactly 20 is not above 20."""
        self.assert_fails("8-1", BUILD, self.changed("8-1", BUILD, "> 20", ">= 20"))

    def test_boss_peak_of_negative_values(self):
        """Boss 8: a peak may be below zero."""
        wrong = self.changed("boss-8", BOSS, "peaks.get(reading.sensor, reading.value)",
                             "peaks.get(reading.sensor, 0)", "main.py")
        self.assert_fails("boss-8", BOSS, wrong)


class WorldNineTest(SolutionCase):
    """Quality Control."""

    def test_job_must_be_frozen(self):
        """9-1: another dataclass option, or none, is not enough."""
        self.assert_fails("9-1", FILL_IN, self.changed("9-1", FILL_IN, "frozen=", "order="))
        self.assert_fails("9-1", BUILD, self.changed("9-1", BUILD, "(frozen=True)", ""))

    def test_shift_with_try_finally(self):
        """9-1: the safer shift is accepted."""
        safer = self.changed("9-1", BUILD, '    yield log\n    log.append("stop")',
                             '    try:\n        yield log\n    finally:\n        log.append("stop")')
        self.assert_passes("9-1", BUILD, safer)

    def test_fan_must_stop(self):
        """9-3: a rule that never stops the fan fails."""
        wrong = self.changed("9-3", BUILD, "    else:\n        fan.stop()\n", "")
        self.assert_fails("9-3", BUILD, wrong)

    def test_old_function_must_go(self):
        """9-4: a second name for f is not a refactoring."""
        starter = LEVELS["9-4"].waves[BUILD].starter
        renamed = starter.replace("print(f(", "count_above = f\nprint(count_above(")
        self.assert_fails("9-4", BUILD, renamed)

    def test_jobs_list_must_not_change(self):
        """9-5: emptying the caller's list fails."""
        self.assert_fails("9-5", BUILD, self.changed("9-5", BUILD, "queue = list(jobs)", "queue = jobs"))

    def test_boss_controller_promises(self):
        """Boss 9: the named limit, the docstring and the order are checked."""
        path = "legacy/controller.py"
        changes = [
            ("value > MAX_TEMPERATURE", "value > 87"),
            ('"""The repaired line controller."""\n', ""),
            ("[value for value in readings if is_hot(value)]",
             "sorted(value for value in readings if is_hot(value))"),
        ]
        for old, new in changes:
            with self.subTest(old=old):
                self.assert_fails("boss-9", BOSS, self.changed("boss-9", BOSS, old, new, path))

    def test_boss_file_is_the_games_own_code(self):
        """Boss 9: the brief says normalise_output comes from the game, so it must."""
        given = LEVELS["boss-9"].waves[BOSS].starter["legacy/text.py"]
        self.assertIn(inspect.getsource(normalise_output).strip(), given)


class WorldTenTest(SolutionCase):
    """Factory Mainframe."""

    def test_merge_sort_must_be_one(self):
        """10-1: sorted() and an insertion sort fail."""
        self.assert_fails("10-1", BUILD, BUILT_IN_SORT)
        self.assert_fails("10-1", BUILD, INSERTION_SORT)

    def test_merge_sort_may_use_a_list_comprehension(self):
        """10-1: the brief does not forbid it."""
        self.assert_passes("10-1", BUILD, LIST_COMPREHENSION_MERGE)

    def test_stack_is_not_a_queue(self):
        """10-2: a depth-first walk does not find the fewest steps."""
        wrong = self.changed("10-2", BUILD, "queue.popleft()", "queue.pop()")
        self.assert_fails("10-2", BUILD, wrong)

    def test_costs_in_any_order(self):
        """10-3: the common Dijkstra that settles nodes on pop is accepted."""
        self.assert_passes("10-3", BUILD, SETTLED_ON_POP)

    def test_greedy_is_not_optimal(self):
        """10-4 and Boss 10: greedy schedules fail."""
        for body in [BY_VALUE, IN_ORDER]:
            with self.subTest(body=body):
                self.assert_fails("10-4", BUILD, self.changed("10-4", BUILD, TABLE_BODY, body))
                self.assert_fails("boss-10", BOSS, self.changed("boss-10", BOSS, TABLE_BODY, body,
                                                                "factory/core.py"))

    def test_die_has_six_sides(self):
        """10-5: a die with five or seven sides fails."""
        for sides in ["5", "7"]:
            with self.subTest(sides=sides):
                wrong = self.changed("10-5", FILL_IN, "randint(1, 6)", f"randint(1, {sides})")
                self.assert_fails("10-5", FILL_IN, wrong)

    def test_boss_factory_mistakes(self):
        """Boss 10: a longer path, a missing stop and rounding too early fail."""
        changes = [
            ("queue.popleft()", "queue.pop()"),
            ('("RUNNING", "stop"): "OFF", ', ""),
            ("speed = speed + gain * (target - speed)",
             "speed = round(speed + gain * (target - speed), 2)"),
        ]
        for old, new in changes:
            with self.subTest(old=old):
                self.assert_fails("boss-10", BOSS, self.changed("boss-10", BOSS, old, new,
                                                                "factory/core.py"))


class CodeInBriefTest(unittest.TestCase):
    """A brief that shows code keeps its indentation on the screen."""

    def test_boss_snippets_are_indented(self):
        """Boss 8: the snippets of the gauntlet are still Python."""
        self.assertIn('\n    print("start")\n', boss_intro_text(LEVELS["boss-8"]))

    def test_report_code_is_indented(self):
        """9-4: the function to report on is shown as it was written."""
        self.assertIn("\n        total = v\n", wave_screen_text(LEVELS["9-4"], 3, ""))


class PlanPlaceTest(unittest.TestCase):
    """Where the plan of a plan-first wave may stand."""

    def test_plan_may_follow_the_module_docstring(self):
        """The starter files of the bosses begin with a docstring."""
        plan = "# read\n# count\n# print\n"
        test = {"require_plan": 3}
        self.assertTrue(run_check(test, f'"""Main program."""\n{plan}x = 1\n').passed)
        self.assertTrue(run_check(test, f'{plan}"""Main program."""\nx = 1\n').passed)
        self.assertFalse(run_check(test, f'"""Main program."""\nx = 1\n{plan}').passed)


if __name__ == "__main__":
    unittest.main()
