"""Tests for grader/checks.py: each kind of test a level can run."""

import unittest

from engine.__main__ import LEVELS_FOLDER
from engine.level_pack import load_levels
from grader.checks import (
    CONSTRUCT_NAMES,
    construct_name,
    count_comments,
    exception_lines,
    normalise_output,
    run_check,
    test_kind,
    values_match,
)


class TestNormaliseOutput(unittest.TestCase):
    """Check how output is tidied before it is compared."""

    def test_trailing_spaces_and_blank_lines_go(self):
        """Spaces at line ends and blank lines at the end are removed."""
        self.assertEqual(normalise_output("ONE  \nTWO\n\n\n"), "ONE\nTWO")

    def test_leading_spaces_stay(self):
        """Spaces at the start of a line matter, so they are kept."""
        self.assertEqual(normalise_output("  ONE\n"), "  ONE")


class TestExpectedStdout(unittest.TestCase):
    """Check the expected_stdout test."""

    def test_right_output_passes(self):
        """The exact output passes."""
        result = run_check({"expected_stdout": "SNEK ONLINE\n"}, 'print("SNEK ONLINE")')
        self.assertTrue(result.passed)
        self.assertEqual(result.message, "")

    def test_wrong_output_shows_both(self):
        """A wrong output fails, showing what was expected and what was printed."""
        result = run_check({"expected_stdout": "A\nB\n"}, 'print("A", "B")')
        self.assertFalse(result.passed)
        self.assertIn("Expected this output:\n    A\n    B", result.message)
        self.assertIn("Your program printed:\n    A B", result.message)

    def test_fake_input_is_used(self):
        """stdin is sent to the program and named in the check."""
        test = {"expected_stdout": "HI SNEK\n", "stdin": "SNEK\n"}
        result = run_check(test, 'print("HI", input())')
        self.assertTrue(result.passed)
        self.assertIn("input", result.name)

    def test_crash_is_explained(self):
        """A program that crashes fails with the error line."""
        result = run_check({"expected_stdout": "X"}, "print(X)")
        self.assertFalse(result.passed)
        self.assertIn("stopped with an error on line 1: NameError", result.message)

    def test_syntax_error_is_explained(self):
        """Code Python cannot read fails with a SyntaxError message."""
        result = run_check({"expected_stdout": "SNEK ONLINE"}, "print(SNEK ONLINE)")
        self.assertIn("SyntaxError", result.message)


class TestExpectedStdoutContains(unittest.TestCase):
    """Check the expected_stdout_contains test."""

    def test_all_pieces_present_passes(self):
        """Every piece appears in the output, so it passes."""
        test = {"expected_stdout_contains": ["Battery: 10 %", "Battery: 15 %"]}
        code = 'print("Battery: 10 %")\nprint("Battery: 15 %")'
        self.assertTrue(run_check(test, code).passed)

    def test_missing_piece_is_named(self):
        """A missing piece fails, and the message names it."""
        test = {"expected_stdout_contains": ["Battery: 10 %", "FULL"]}
        result = run_check(test, 'print("Battery: 10 %")')
        self.assertFalse(result.passed)
        self.assertIn("should contain: FULL", result.message)


class TestCall(unittest.TestCase):
    """Check function tests."""

    CODE = (
        "def add(a, b):\n"
        "    return a + b\n"
        "\n"
        "def pair():\n"
        "    return 1, 2\n"
        "\n"
        "def both():\n"
        "    return {3, 1, 2}\n"
    )

    def test_right_return_value_passes(self):
        """The function returns the expected value."""
        result = run_check({"call": "add", "args": [2, 3], "expected": 5}, self.CODE)
        self.assertTrue(result.passed)
        self.assertEqual(result.name, "add(2, 3) returns 5")

    def test_wrong_return_value_is_shown(self):
        """A wrong value fails, showing what came back."""
        result = run_check({"call": "add", "args": [2, 3], "expected": 6}, self.CODE)
        self.assertFalse(result.passed)
        self.assertIn("should return 6, but it returned 5", result.message)

    def test_floats_match_closely(self):
        """0.1 + 0.2 matches 0.3."""
        result = run_check({"call": "add", "args": [0.1, 0.2], "expected": 0.3}, self.CODE)
        self.assertTrue(result.passed)

    def test_tuple_matches_a_list(self):
        """A returned tuple matches a TOML list."""
        self.assertTrue(run_check({"call": "pair", "expected": [1, 2]}, self.CODE).passed)

    def test_set_matches_a_sorted_list(self):
        """A returned set matches the sorted list of its items."""
        self.assertTrue(run_check({"call": "both", "expected": [1, 2, 3]}, self.CODE).passed)

    def test_missing_function(self):
        """Calling a function that is not there says so."""
        result = run_check({"call": "move", "expected": 1}, self.CODE)
        self.assertFalse(result.passed)
        self.assertIn("no function named move", result.message)

    def test_error_inside_the_function(self):
        """An error inside the function is reported."""
        result = run_check({"call": "add", "args": [1, "x"], "expected": 1}, self.CODE)
        self.assertIn("TypeError", result.message)

    def test_value_that_is_not_json(self):
        """A value JSON cannot hold is shown with repr and fails."""
        code = "def make():\n    return object\n"
        result = run_check({"call": "make", "expected": "object"}, code)
        self.assertFalse(result.passed)
        self.assertIn("<class 'object'>", result.message)

    def test_printing_does_not_confuse_the_result(self):
        """What the player's code prints is not taken as the result."""
        code = 'print("HELLO")\ndef five():\n    print("5")\n    return 5\n'
        self.assertTrue(run_check({"call": "five", "expected": 5}, code).passed)


class TestValuesMatch(unittest.TestCase):
    """Check how returned values are compared."""

    def test_bools_do_not_match_numbers(self):
        """True does not match 1."""
        self.assertFalse(values_match(True, 1))
        self.assertTrue(values_match(False, False))

    def test_nested_lists_and_dicts(self):
        """Lists and dictionaries match item by item."""
        self.assertTrue(values_match({"a": [1, 2.0]}, {"a": [1, 2]}))
        self.assertFalse(values_match({"a": [1]}, {"a": [1, 2]}))
        self.assertFalse(values_match({"a": 1}, {"b": 1}))

    def test_text(self):
        """Text matches only the same text."""
        self.assertTrue(values_match("OK", "OK"))
        self.assertFalse(values_match("OK", "ok"))


class TestRequireAndForbid(unittest.TestCase):
    """Check the AST rules."""

    def test_require_passes_when_used(self):
        """Code with a while loop passes require While."""
        code = "n = 0\nwhile n < 3:\n    n += 1\n"
        result = run_check({"require": ["While"]}, code)
        self.assertTrue(result.passed)
        self.assertEqual(result.name, "uses a while loop")

    def test_require_fails_with_friendly_name(self):
        """Code without a for loop fails require For, naming it kindly."""
        result = run_check({"require": ["For"]}, "print(1)")
        self.assertFalse(result.passed)
        self.assertIn("must use a for loop", result.message)

    def test_forbid(self):
        """forbid fails when the construct is used and passes when it is not."""
        code = "for n in range(3):\n    print(n)\n"
        self.assertFalse(run_check({"forbid": ["For"]}, code).passed)
        self.assertTrue(run_check({"forbid": ["While"]}, code).passed)

    def test_unreadable_code(self):
        """Code that is not Python fails, saying why."""
        result = run_check({"require": ["Call"]}, "print(SNEK ONLINE)")
        self.assertFalse(result.passed)
        self.assertIn("Python cannot read your code", result.message)

    def test_unknown_construct_shows_its_own_name(self):
        """A node type with no friendly name is shown as it is."""
        self.assertEqual(construct_name("TryStar"), "TryStar")

    def test_every_construct_the_levels_name_has_a_friendly_name(self):
        """No player reads "must use Nonlocal"."""
        nameless = set()
        for level in load_levels(LEVELS_FOLDER):
            for wave in level.waves:
                for test in wave.tests:
                    for node_type in test.get("require", []) + test.get("forbid", []):
                        if node_type not in CONSTRUCT_NAMES:
                            nameless.add(node_type)
        self.assertEqual(nameless, set())


class TestExceptionLines(unittest.TestCase):
    """Finding the exceptions in the text of an error."""

    def test_every_kind_of_exception_is_found(self):
        """Also one of the player's own classes, and one without a message."""
        for line in ["KeyError: 'arm'", "robot.BatteryError: empty", "faults.JamFault", "SystemExit: 2"]:
            with self.subTest(line=line):
                text = f'Traceback (most recent call last):\n  File "main.py", line 1\n    go()\n{line}\n'
                self.assertEqual(exception_lines(text), [line])

    def test_two_tracebacks_give_two_lines(self):
        """The second exception came while the first was handled."""
        one = 'Traceback (most recent call last):\n  File "main.py", line 1\nKeyError: 1\n'
        between = "\nDuring handling of the above exception, another exception occurred:\n\n"
        two = 'Traceback (most recent call last):\n  File "main.py", line 3\nmain.Stop: jam\nmore text\n'
        self.assertEqual(exception_lines(one + between + two), ["KeyError: 1", "main.Stop: jam"])

    def test_no_traceback(self):
        """Text without one gives nothing."""
        self.assertEqual(exception_lines("Ran 1 test in 0.1s\n\nOK\n"), [])


class TestRequireComment(unittest.TestCase):
    """Check the comment test."""

    def test_comment_passes(self):
        """A # comment passes."""
        self.assertTrue(run_check({"require_comment": True}, '# Say hi\nprint("HI")').passed)

    def test_hash_inside_a_string_is_not_a_comment(self):
        """A # inside a string does not count."""
        result = run_check({"require_comment": True}, 'print("# not a comment")')
        self.assertFalse(result.passed)

    def test_count_comments_on_bad_code(self):
        """Code that cannot be split into tokens gives None."""
        self.assertIsNone(count_comments('print("unclosed'))


class TestTestKind(unittest.TestCase):
    """Check how the kind of a test is found."""

    def test_kind_is_the_known_key(self):
        """The known key decides the kind; other keys like stdin are ignored."""
        self.assertEqual(test_kind({"stdin": "x", "expected_stdout": "y"}), "expected_stdout")

    def test_unknown_kind(self):
        """A table without a known key has no kind and fails when run."""
        self.assertIsNone(test_kind({"stdin": "x"}))
        self.assertFalse(run_check({"stdin": "x"}, "print(1)").passed)



class TestTimeLimit(unittest.TestCase):
    """A wave may give its program more or less time than the default 2 seconds."""

    SLEEPY = 'import time\ntime.sleep(0.6)\nprint("OK")\n'
    TEST = {"expected_stdout": "OK\n"}

    def test_default_limit_lets_a_short_sleep_pass(self):
        """0.6 seconds is within the default."""
        self.assertTrue(run_check(self.TEST, self.SLEEPY).passed)

    def test_a_shorter_limit_is_used_and_named_in_the_message(self):
        """With 0.2 seconds the same program times out, and the message says 0.2."""
        result = run_check(self.TEST, self.SLEEPY, time_limit=0.2)
        self.assertFalse(result.passed)
        self.assertIn("0.2 seconds", result.message)

    def test_every_kind_of_check_takes_the_limit(self):
        """Output, contains and function-call checks all run the program."""
        contains = {"expected_stdout_contains": ["OK"]}
        call = {"call": "f", "args": [], "expected": 1}
        function = "import time\ntime.sleep(0.6)\ndef f():\n    return 1\n"
        self.assertFalse(run_check(contains, self.SLEEPY, time_limit=0.2).passed)
        self.assertFalse(run_check(call, function, time_limit=0.2).passed)
        self.assertTrue(run_check({"require": ["Call"]}, self.SLEEPY, time_limit=0.2).passed)


class ImportedCallTests(unittest.TestCase):
    """require_call accepts every way of importing a function."""

    def passes(self, wanted, code):
        """Return True if `code` calls `wanted`."""
        return run_check({"require_call": [wanted]}, code).passed

    def test_from_import_counts_as_the_module_call(self):
        """from heapq import heappop, then heappop(), calls heapq.heappop."""
        self.assertTrue(self.passes("heapq.heappop", "from heapq import heappop\nheappop([1])"))
        self.assertTrue(self.passes("heapq.heappop", "import heapq as h\nh.heappop([1])"))

    def test_module_call_counts_as_the_short_name(self):
        """import pathlib, then pathlib.Path(), calls Path."""
        self.assertTrue(self.passes("Path", "import pathlib\npathlib.Path('a')"))

    def test_another_function_does_not_count(self):
        """A method or a function from another module is not the wanted one."""
        self.assertFalse(self.passes("count", "[1].count(1)"))
        self.assertFalse(self.passes("copy.deepcopy", "from mine import deepcopy\ndeepcopy([])"))
        self.assertFalse(self.passes("heapq.heappop", "def heappop(a):\n    pass\nheappop([])"))


if __name__ == "__main__":
    unittest.main()
