"""The tests a level can run on a player's code, one function per kind of test.

Each [[wave.test]] table in a level.toml has one key that says what kind of
test it is (see TEST_KINDS and docs/design/phase-2-grader.md). run_check
picks the right function, runs it and returns a CheckResult: did the code
pass, and if not, a message that helps the player fix it.
"""

import ast
import io
import json
import math
import re
import tokenize

from runner.process import DEFAULT_TIME_LIMIT, MAIN_FILE, Project, run_code, run_files, run_project

# The keys that say what kind of test a [[wave.test]] table is.
TEST_KINDS = [
    "expected_stdout",
    "expected_stdout_contains",
    "call",
    "require",
    "forbid",
    "require_comment",
    "expected_file",
    "catches",
    "require_call",
    "require_plan",
    "unittest",
    "hidden",
]

# Friendly names for the Python constructs the levels ask for or forbid. Any
# other AST node type is shown by its own name.
CONSTRUCT_NAMES = {
    "Call": "a function call",
    "Assign": "an assignment (=)",
    "AugAssign": "an update like += or -=",
    "BinOp": "an arithmetic operator",
    "Compare": "a comparison",
    "Name": "a variable",
    "Subscript": "indexing or slicing",
    "Slice": "a slice like [0:5]",
    "BoolOp": "and / or",
    "If": "an if statement",
    "While": "a while loop",
    "For": "a for loop",
    "Break": "break",
    "Continue": "continue",
    "FunctionDef": "a function definition (def)",
    "Return": "return",
    "ClassDef": "a class",
    "Try": "try / except",
    "With": "a with block",
    "List": "a list",
    "Tuple": "a tuple",
    "Set": "a set",
    "Dict": "a dictionary",
    "JoinedStr": "an f-string",
    "Lambda": "a lambda",
    "ListComp": "a list comprehension",
    "GeneratorExp": "a generator expression",
    "IfExp": "a one-line if / else",
    "Match": "a match statement",
    "Add": "the + operator",
    "FloorDiv": "the // operator",
    "Mod": "the % operator",
    "BitAnd": "the & operator",
    "BitOr": "the | operator",
    "BitXor": "the ^ operator",
    "In": "the in operator",
    "Is": "the is operator",
    "keyword": "a keyword argument like tolerance=0.01",
    "Starred": "a star before a name, like *rest",
    "AnnAssign": "a type hint like count: int",
    "Raise": "raise",
    "Assert": "assert",
    "Import": "import",
    "ImportFrom": "from ... import",
    "Global": "global",
    "Nonlocal": "nonlocal",
    "Yield": "yield",
    "YieldFrom": "yield from",
}

# The files used for a function test: the player's code, a small script
# that calls the function, and the call to make.
PLAYER_FILE = "player.py"
CALL_FILE = "call.json"
CALL_SCRIPT_FILE = "call_function.py"

# The call script prints the result on a line starting with this marker, so
# it can be told apart from anything the player's code prints.
RESULT_MARKER = "@@PYTHON-BYTES-RESULT@@ "

CALL_SCRIPT = '''"""Load player.py, call one of its functions and print the result as JSON."""

import importlib.util
import json

MARKER = "@@PYTHON-BYTES-RESULT@@ "


def as_json_value(value):
    """Turn a set into a sorted list, so json.dumps can write it."""
    if isinstance(value, (set, frozenset)):
        return sorted(value)
    raise TypeError(f"cannot write {value!r} as JSON")


with open("call.json", encoding="utf-8") as call_file:
    call = json.load(call_file)

if "module" in call:
    player = importlib.import_module(call["module"])
else:
    spec = importlib.util.spec_from_file_location("player", "player.py")
    player = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(player)

if not hasattr(player, call["name"]):
    print(MARKER + "MISSING")
else:
    function = getattr(player, call["name"])
    result = function(*call["args"])
    try:
        print(MARKER + "VALUE " + json.dumps(result, default=as_json_value))
    except TypeError:
        print(MARKER + "OTHER " + repr(result))
'''


# The files for a "catches" test: which test function to run, and the code
# that replaces the function it tests.
CATCH_FILE = "catch.json"
CATCH_SCRIPT_FILE = "run_test.py"

CATCH_SCRIPT = '''"""Load player.py, swap one function, and run one of the player's test functions."""

import importlib.util
import json

MARKER = "@@PYTHON-BYTES-RESULT@@ "

with open("catch.json", encoding="utf-8") as catch_file:
    catch = json.load(catch_file)

spec = importlib.util.spec_from_file_location("player", "player.py")
player = importlib.util.module_from_spec(spec)
spec.loader.exec_module(player)

if not callable(getattr(player, catch["test"], None)):
    print("\\n" + MARKER + "MISSING")
else:
    # The test looks the function up by name when it runs, so it gets this one.
    exec(catch["source"], player.__dict__)
    try:
        getattr(player, catch["test"])()
    except AssertionError:
        print("\\n" + MARKER + "CAUGHT")
    else:
        print("\\n" + MARKER + "PASSED")
'''


class CheckResult:
    """The result of one check on the player's code.

    Attributes:
        passed: True if the code passed the check.
        name: what was checked, for example "prints the right output".
        message: why the check failed, to help the player; "" if it passed.
        error_text: the traceback when the program crashed on the player's
            own lines, or "". Its line numbers are those of the code.
    """

    def __init__(self, passed, name, message="", expected=None, printed=None, error_text="",
                 timed_out=False):
        """Remember the result, the name and the message.

        `expected` and `printed` are given when two outputs did not match.
        """
        self.expected = expected
        self.printed = printed
        self.passed = passed
        self.name = name
        self.message = message
        self.error_text = error_text
        self.timed_out = timed_out


def normalise_output(text):
    """Return `text` without spaces at the ends of lines or blank lines at the end.

    Output is compared after this, so an invisible trailing space or a
    missing last new line never fails a player.
    """
    lines = []
    for line in text.splitlines():
        lines.append(line.rstrip())
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def indent_block(text):
    """Return `text` with every line indented by 4 spaces, for messages."""
    if text == "":
        return "    (nothing)"
    lines = []
    for line in text.splitlines():
        lines.append("    " + line)
    return "\n".join(lines)


def construct_name(node_type):
    """Return the friendly name of an AST node type, for example "a while loop"."""
    return CONSTRUCT_NAMES.get(node_type, node_type)


def problem_with_run(result, time_limit=DEFAULT_TIME_LIMIT):
    """Return a message if the program crashed or timed out, or "" if it ran fine."""
    if result.timed_out:
        return (f"Your program ran for more than {time_limit:g} seconds. "
                "Is there a loop that never ends?")
    if result.exit_code != 0:
        if result.project_paths:
            place = result.error_place()
            where = "" if place is None else f" in {place[0]} on line {place[1]}"
            return f"Your program stopped with an error{where}: {result.error_line()}"
        number = result.error_line_number()
        if number is None:
            return f"Your program stopped with an error: {result.error_line()}"
        return f"Your program stopped with an error on line {number}: {result.error_line()}"
    return ""


def exception_lines(error_text):
    """Return the line that names the exception of each traceback in `error_text`, in order.

    In a traceback the lines about places in the code are indented, so the
    exception is on the first line that is not. Finding it like this works
    for every exception, also one the player made: "robot.BatteryError: empty".
    """
    found = []
    in_traceback = False
    for line in error_text.splitlines():
        if line.startswith("Traceback (most recent call last)"):
            in_traceback = True
        elif in_traceback and line and not line.startswith(" "):
            found.append(line)
            in_traceback = False
    return found


def traceback_of(test, result):
    """Return the traceback to keep for a crashed test.

    A test that changes values runs rewritten code, whose line numbers are
    not the player's, so nothing is kept for it.
    """
    if "values" in test:
        return ""
    return result.stderr


def input_note(test):
    """Return " (input: ...)" for a test that has fake input, or ""."""
    if "stdin" in test:
        return f" (input: {test['stdin']!r})"
    return ""


def values_note(test):
    """Return the words for a test that changes values, or ""."""
    if "values" not in test:
        return ""
    changes = []
    for variable, value in test["values"].items():
        changes.append(f"{variable} = {value!r}")
    return " when the grader sets " + ", ".join(changes)


def change_values(code, values):
    """Return (new code, missing names): `code` with other values for some variables.

    For each name in `values`, the first top-level line `name = ...` gets the
    new value. A program that really works from its variables then prints
    something else; a program that only prints the expected text does not.
    `code` must be readable by Python.
    """
    tree = ast.parse(code)
    missing = list(values)
    for statement in tree.body:
        if not isinstance(statement, ast.Assign) or len(statement.targets) != 1:
            continue
        target = statement.targets[0]
        if isinstance(target, ast.Name) and target.id in missing:
            statement.value = ast.Constant(values[target.id])
            missing.remove(target.id)
    return ast.unparse(tree), missing


def code_for_test(test, code):
    """Return (the code to run, "") or (None, why the test cannot change its values)."""
    if "values" not in test:
        return code, ""
    problem = parse_problem(code)
    if problem:
        return None, problem
    changed, missing = change_values(code, test["values"])
    if missing:
        return None, (f"Keep a line  {missing[0]} = ...  in your code: the grader gives "
                      "it another value to test your program.")
    return changed, ""


def check_expected_stdout(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """The program must print exactly test["expected_stdout"]."""
    name = "prints the right output" + values_note(test) + input_note(test)
    code, problem = code_for_test(test, code)
    if problem:
        return CheckResult(False, name, problem)
    result = run_code(code, test.get("stdin", ""), time_limit, test.get("data"))
    problem = problem_with_run(result, time_limit)
    if problem:
        return CheckResult(False, name, problem, error_text=traceback_of(test, result))
    expected = normalise_output(test["expected_stdout"])
    printed = normalise_output(result.stdout)
    if printed == expected:
        return CheckResult(True, name)
    message = ("Expected this output:\n" + indent_block(expected)
               + "\nYour program printed:\n" + indent_block(printed))
    return CheckResult(False, name, message, expected=expected, printed=printed)


def check_expected_stdout_contains(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """Every text in test["expected_stdout_contains"] must appear in the output."""
    pieces = test["expected_stdout_contains"]
    name = "prints " + ", ".join(pieces) + values_note(test) + input_note(test)
    # The name is one line of the results, also when a piece has several.
    name = name.replace("\n", " / ")
    code, problem = code_for_test(test, code)
    if problem:
        return CheckResult(False, name, problem)
    result = run_code(code, test.get("stdin", ""), time_limit, test.get("data"))
    problem = problem_with_run(result, time_limit)
    if problem:
        return CheckResult(False, name, problem, error_text=traceback_of(test, result))
    printed = normalise_output(result.stdout)
    missing = []
    for piece in pieces:
        if piece not in printed:
            missing.append(piece)
    if not missing:
        return CheckResult(True, name)
    message = ("The output should contain: " + ", ".join(missing)
               + "\nYour program printed:\n" + indent_block(printed))
    return CheckResult(False, name, message)


def values_match(got, expected):
    """Return True if a value returned by the player's function matches `expected`.

    Numbers with a decimal point match when they are equal to about 9
    decimal places, so 0.1 + 0.2 matches 0.3. True and False only match
    True and False, not 1 and 0. Lists and dictionaries match when every
    item matches.
    """
    if isinstance(got, bool) or isinstance(expected, bool):
        return isinstance(got, bool) and isinstance(expected, bool) and got == expected
    if isinstance(got, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(got, expected, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(got, list) and isinstance(expected, list):
        if len(got) != len(expected):
            return False
        for index in range(len(got)):
            if not values_match(got[index], expected[index]):
                return False
        return True
    if isinstance(got, dict) and isinstance(expected, dict):
        if set(got) != set(expected):
            return False
        for key in got:
            if not values_match(got[key], expected[key]):
                return False
        return True
    return got == expected


def check_expected_file(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """After the run, the file test["expected_file"]["name"] must hold its "contents"."""
    wanted = test["expected_file"]
    file_name = wanted["name"]
    name = f"writes the right {file_name}" + input_note(test)
    code, problem = code_for_test(test, code)
    if problem:
        return CheckResult(False, name, problem)
    data = test.get("data", {})
    result = run_code(code, test.get("stdin", ""), time_limit, data)
    problem = problem_with_run(result, time_limit)
    if problem:
        return CheckResult(False, name, problem, error_text=traceback_of(test, result))
    written = result.written.get(file_name, data.get(file_name))
    if written is None:
        return CheckResult(False, name, f"Your program did not write {file_name}.")
    expected = normalise_output(wanted["contents"])
    found = normalise_output(written)
    if found == expected:
        return CheckResult(True, name)
    message = (f"Expected in {file_name}:\n" + indent_block(expected)
               + "\nYour file holds:\n" + indent_block(found))
    return CheckResult(False, name, message, expected=expected, printed=found)


def call_text(test):
    """Return the call a function test makes, for example "distance(3, 4)"."""
    arguments = []
    for argument in test.get("args", []):
        arguments.append(repr(argument))
    return f"{test['call']}({', '.join(arguments)})"


def find_result_line(stdout):
    """Return what the call script printed after the marker, or None."""
    found = None
    for line in stdout.splitlines():
        if line.startswith(RESULT_MARKER):
            found = line[len(RESULT_MARKER):]
    return found


def run_players_test(test, code, source, time_limit):
    """Run the player's test function against `source`.

    Return (what happened, ""), where what happened is "PASSED", "CAUGHT" (an
    assert failed) or "MISSING", or (None, a CheckResult-ready problem).
    """
    wanted = test["catches"]
    catch_json = json.dumps({"test": wanted["test"], "source": source})
    files = {PLAYER_FILE: code, CATCH_FILE: catch_json, CATCH_SCRIPT_FILE: CATCH_SCRIPT}
    result = run_files(files, CATCH_SCRIPT_FILE, test.get("stdin", ""), time_limit,
                       test.get("data"))
    problem = problem_with_run(result, time_limit)
    if problem:
        return None, problem
    found = find_result_line(result.stdout)
    if found is None:
        return None, "Your program stopped before your test could run."
    return found, ""


def check_catches(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """The player's test function must tell a correct function from a broken one.

    test["catches"] names the player's test function, and holds the source of
    a correct and of a broken version of the function it tests. The test must
    pass with the first and fail an assert with the second.
    """
    wanted = test["catches"]
    test_name = wanted["test"]
    name = f"{test_name}() catches a broken {wanted['function']}"
    outcome, problem = run_players_test(test, code, wanted["correct"], time_limit)
    if outcome == "MISSING":
        problem = f"Your code has no function named {test_name}."
    elif outcome == "CAUGHT":
        problem = f"{test_name}() fails even when {wanted['function']} is correct."
    if problem:
        return CheckResult(False, name, problem)
    outcome, problem = run_players_test(test, code, wanted["broken"], time_limit)
    if outcome == "PASSED":
        problem = (f"{test_name}() still passes when {wanted['function']} is broken. "
                   "Assert more, for example at the boundary.")
    if problem:
        return CheckResult(False, name, problem)
    return CheckResult(True, name)


def check_call(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """Calling test["call"] with test["args"] must return test["expected"]."""
    call = call_text(test)
    name = f"{call} returns {test['expected']!r}"
    wanted = {"name": test["call"], "args": test.get("args", [])}
    if isinstance(code, Project):
        wanted["module"] = test["module"]
        extra = {CALL_FILE: json.dumps(wanted), CALL_SCRIPT_FILE: CALL_SCRIPT}
        result = run_project(code, test.get("stdin", ""), time_limit, test.get("data"),
                             ("run", CALL_SCRIPT_FILE), extra)
    else:
        files = {PLAYER_FILE: code, CALL_FILE: json.dumps(wanted), CALL_SCRIPT_FILE: CALL_SCRIPT}
        result = run_files(files, CALL_SCRIPT_FILE, test.get("stdin", ""), time_limit,
                           test.get("data"))
    problem = problem_with_run(result, time_limit)
    if problem:
        return CheckResult(False, name, problem, error_text=traceback_of(test, result))
    found = find_result_line(result.stdout)
    if found is None or found == "MISSING":
        return CheckResult(False, name, f"Your code has no function named {test['call']}.")
    if found.startswith("VALUE "):
        got = json.loads(found[len("VALUE "):])
        if values_match(got, test["expected"]):
            return CheckResult(True, name)
        shown = repr(got)
    else:
        shown = found[len("OTHER "):]
    return CheckResult(False, name, f"{call} should return {test['expected']!r}, "
                                    f"but it returned {shown}.")


def parse_problem(code):
    """Return a message if Python cannot read `code`, or "" if it can."""
    try:
        ast.parse(code)
    except SyntaxError as error:
        message = re.sub(r" \(detected at line \d+\)", "", error.msg)
        return f"Python cannot read your code: {message} (line {error.lineno})."
    return ""


def node_types_used(code):
    """Return the set of AST node type names in `code`, for example {"Call", "Constant"}."""
    names = set()
    for node in ast.walk(ast.parse(code)):
        names.add(type(node).__name__)
    return names


def check_require(test, code):
    """The code must use every construct in test["require"]."""
    friendly = []
    for node_type in test["require"]:
        friendly.append(construct_name(node_type))
    name = "uses " + ", ".join(friendly)
    problem = parse_problem(code)
    if problem:
        return CheckResult(False, name, problem)
    used = node_types_used(code)
    missing = []
    for node_type in test["require"]:
        if node_type not in used:
            missing.append(construct_name(node_type))
    if not missing:
        return CheckResult(True, name)
    return CheckResult(False, name, "Your code must use " + ", ".join(missing) + ".")


def check_forbid(test, code):
    """The code must not use any construct in test["forbid"]."""
    friendly = []
    for node_type in test["forbid"]:
        friendly.append(construct_name(node_type))
    name = "does not use " + ", ".join(friendly)
    problem = parse_problem(code)
    if problem:
        return CheckResult(False, name, problem)
    used = node_types_used(code)
    found = []
    for node_type in test["forbid"]:
        if node_type in used:
            found.append(construct_name(node_type))
    if not found:
        return CheckResult(True, name)
    return CheckResult(False, name, "This task must be solved without " + ", ".join(found) + ".")


def count_comments(code):
    """Return how many # comments `code` has, or None if Python cannot read it.

    The AST leaves comments out, so they are found with tokenize, which
    splits code into its pieces (names, numbers, comments, ...).
    """
    count = 0
    try:
        for token in tokenize.generate_tokens(io.StringIO(code).readline):
            if token.type == tokenize.COMMENT:
                count = count + 1
    except (tokenize.TokenError, SyntaxError):
        return None
    return count


def check_require_comment(test, code):
    """The code must have at least one # comment."""
    name = "has a comment"
    comments = count_comments(code)
    if comments is None:
        return CheckResult(False, name, parse_problem(code) or "Python cannot read your code.")
    if comments > 0:
        return CheckResult(True, name)
    return CheckResult(False, name, "Add a # comment that says what your code does.")


def imported_names(tree):
    """Return {name in the code: full dotted name} for every import in `tree`."""
    names = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    names[alias.asname] = alias.name
                else:
                    first = alias.name.split(".")[0]
                    names[first] = first
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            for alias in node.names:
                names[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return names


def names_of_call(written, imports):
    """Return every name a call written as `written` goes by.

    The same function can be imported in more than one way: after
    `from heapq import heappop`, heappop() is also heapq.heappop(), and after
    `import pathlib`, pathlib.Path() is also Path().
    """
    names = {written}
    first, dot, rest = written.partition(".")
    if first in imports:
        full = imports[first] + dot + rest
        names.add(full)
        names.add(full.split(".")[-1])
    return names


def check_require_call(test, code):
    """The code must call every name in test["require_call"], for example "csv.reader"."""
    wanted = test["require_call"]
    name = "calls " + ", ".join(wanted)
    problem = parse_problem(code)
    if problem:
        return CheckResult(False, name, problem)
    tree = ast.parse(code)
    imports = imported_names(tree)
    called = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            called.update(names_of_call(ast.unparse(node.func), imports))
    missing = [call for call in wanted if call not in called]
    if not missing:
        return CheckResult(True, name)
    return CheckResult(False, name, "Your code must call " + ", ".join(missing) + ".")


def plan_lines(code):
    """Return how many comment lines with words come before the first statement.

    A module docstring at the top is not counted as a statement, so the plan
    may stand above or below it. `code` must be readable by Python.
    """
    tree = ast.parse(code)
    statements = tree.body
    if ast.get_docstring(tree) is not None:
        statements = statements[1:]
    first_line = None
    if statements:
        first_line = statements[0].lineno
    count = 0
    for token in tokenize.generate_tokens(io.StringIO(code).readline):
        if token.type != tokenize.COMMENT or not token.string.strip("# \t"):
            continue
        before_code = first_line is None or token.start[0] < first_line
        if before_code and token.line.lstrip().startswith("#"):
            count = count + 1
    return count


def check_require_plan(test, code):
    """The code must start with at least test["require_plan"] comment lines of plan."""
    wanted = test["require_plan"]
    name = f"starts with a plan of {wanted} comment lines"
    problem = parse_problem(code)
    if problem:
        return CheckResult(False, name, problem)
    found = plan_lines(code)
    if found >= wanted:
        return CheckResult(True, name)
    return CheckResult(False, name, f"Plan first: write at least {wanted} # comment lines above "
                                    f"your first line of code (found {found}).")


def check_unittest(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """The tests of the file test["unittest"] must run and all pass."""
    test_file = test["unittest"]
    name = f"passes the tests in {test_file}"
    result = run_project(code, test.get("stdin", ""), time_limit, test.get("data"),
                         ("unittest", test_file))
    count = re.search(r"^Ran (\d+) tests?", result.stderr, re.MULTILINE)
    if result.finished_cleanly() and count is not None and int(count.group(1)) > 0:
        return CheckResult(True, name)
    if result.timed_out:
        return CheckResult(False, name, problem_with_run(result, time_limit))
    failed = re.findall(r"^(?:FAIL|ERROR): (\w+)", result.stderr, re.MULTILINE)
    if not failed:
        message = f"The tests did not run. {result.error_line()}".strip()
        return CheckResult(False, name, message, error_text=result.stderr)
    if "Failed to import test module" in result.stderr:
        message = f"{test_file} could not start"
    else:
        message = "These tests fail: " + ", ".join(failed)
    # The exception says more than the test's name. No error_text is kept:
    # the failure is not a crash to mark in the editor.
    reasons = exception_lines(result.stderr)
    if reasons:
        message = f"{message}. {reasons[0]}"
    return CheckResult(False, name, message)


def check_hidden(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """One test method of a suite the player cannot see must pass."""
    name = test["title"]
    suite_name = test["hidden"]
    project = code
    if not isinstance(code, Project):
        project = Project({MAIN_FILE: code})
    target = f"{suite_name.removesuffix('.py')}.{test['case']}"
    result = run_project(project, test.get("stdin", ""), time_limit, test.get("data"),
                         ("unittest", target), {suite_name: test["suite"]})
    if result.finished_cleanly() and re.search(r"^Ran 1 test", result.stderr, re.MULTILINE):
        return CheckResult(True, name)
    if result.timed_out:
        return CheckResult(False, name, problem_with_run(result, time_limit), timed_out=True)
    # The last exception line says what went wrong, without showing the test.
    reasons = exception_lines(result.stderr)
    message = reasons[-1] if reasons else result.error_line()
    return CheckResult(False, name, message)


def source_to_read(test, code):
    """Return (the source a rule about the code reads, "") or (None, why it cannot).

    For a project this is the test's `file`, or all the player's files. A
    plan is looked for in main.py unless the test names another file.
    """
    if not isinstance(code, Project):
        return code, ""
    paths = list(code.files)
    if "file" in test:
        paths = [test["file"]]
    elif "require_plan" in test:
        paths = ["main.py"]
    sources = []
    for path in paths:
        source = code.all_files()[path]
        problem = parse_problem(source)
        if problem:
            return None, f"{path}: {problem}"
        sources.append(source)
    return "\n".join(sources), ""


# Which function runs each kind of test.
CHECK_FUNCTIONS = {
    "expected_stdout": check_expected_stdout,
    "expected_stdout_contains": check_expected_stdout_contains,
    "call": check_call,
    "expected_file": check_expected_file,
    "catches": check_catches,
    "require": check_require,
    "forbid": check_forbid,
    "require_comment": check_require_comment,
    "require_call": check_require_call,
    "require_plan": check_require_plan,
    "unittest": check_unittest,
    "hidden": check_hidden,
}


def test_kind(test):
    """Return the kind of a test table, for example "expected_stdout", or None."""
    for kind in TEST_KINDS:
        if kind in test:
            return kind
    return None


# The kinds of test that run the player's program, and so have a time limit.
RUNNING_KINDS = ["expected_stdout", "expected_stdout_contains", "call", "expected_file", "catches",
                 "unittest", "hidden"]


def run_check(test, code, time_limit=DEFAULT_TIME_LIMIT):
    """Run one [[wave.test]] table on the player's code and return a CheckResult.

    `time_limit` is how many seconds the program may run, for the kinds of
    test that run it.
    """
    kind = test_kind(test)
    if kind is None:
        return CheckResult(False, "unknown test", "This test has no kind the grader knows.")
    check_function = CHECK_FUNCTIONS[kind]
    if kind in RUNNING_KINDS:
        return check_function(test, code, time_limit)
    source, problem = source_to_read(test, code)
    if problem:
        return CheckResult(False, "can read your code", problem)
    return check_function(test, source)
