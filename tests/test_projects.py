"""Project waves: a program of several files that import each other."""

import json
import unittest

from engine.commands import handle_line
from engine.game_state import GameState
from engine.level_pack import LevelError, load_level
from engine.save_file import load_progress, save_progress
from engine.submission import grade_text
from engine.wave_report import submit_report
from engine.wave_screen import WaveScreen
from grader.checks import run_check
from grader.level_limits import check_wave
from grader.progression import code_fields
from runner.process import Project, run_code
from tests.helpers import make_temporary_folder

PROJECT = ["main.py", "lab/__init__.py", "lab/robot.py", "test_robot.py"]

TEST_FILE = '''import contextlib
import io
import unittest


class TestRobot(unittest.TestCase):
    def test_name(self):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            from lab.robot import name
        self.assertEqual(printed.getvalue(), "")
        self.assertEqual(name(), "SNEK")
'''

STARTER = {"main.py": '"""Start the lab."""\n', "lab/__init__.py": '"""The lab."""\n',
           "lab/robot.py": '"""The robot."""\n', "test_robot.py": TEST_FILE}

ROBOT = '''"""The robot."""


def name():
    """Return the name."""
    return "SNEK"
'''

REFERENCE = {"main.py": '"""Start the lab."""\n# Say the name.\nfrom lab.robot import name\n\n'
                        'if __name__ == "__main__":\n    print(name())\n',
             "lab/robot.py": ROBOT}

LEVEL = '''
[level]
id = "1-1"
title = "Lab"
world = 1
new_concepts = ["a", "b"]
power_up = "status"
cutscene = "print(1)"
tips = ["a", "b"]

[[wave]]
kind = "build"
brief = "Build it."
goal = "Build it."
project = ["main.py", "lab/__init__.py", "lab/robot.py", "test_robot.py"]
readonly = ["test_robot.py"]

[[wave.test]]
unittest = "test_robot.py"

[[wave.test]]
expected_stdout = "SNEK\\n"
'''


def write_level(test, toml=LEVEL):
    """Write the fixture level with its folders; return the path of level.toml."""
    folder = make_temporary_folder(test) / "1-1-lab"
    for name, files in (("starter", STARTER), ("reference", REFERENCE),
                        ("wrong", {"lab/robot.py": ROBOT + "\nprint(name())\n"})):
        for path, text in files.items():
            (folder / name / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / name / path).write_text(text, encoding="utf-8")
    (folder / "level.toml").write_text(toml, encoding="utf-8")
    return folder / "level.toml"


class TestLoading(unittest.TestCase):
    """Reading a project wave."""

    def test_folders_become_files(self):
        """reference/ is laid over the editable starter files."""
        wave = load_level(write_level(self)).waves[0]
        self.assertEqual(wave.project, PROJECT)
        self.assertEqual(sorted(wave.reference), ["lab/__init__.py", "lab/robot.py", "main.py"])
        self.assertEqual(wave.reference["lab/robot.py"], ROBOT)
        self.assertEqual(check_wave(1, 1, wave), [])

    def test_bad_projects_are_refused(self):
        """Missing files, paths outside the folder and odd tests are errors."""
        for old, new in (('"lab/robot.py", ', '"lab/gone.py", '),
                         ('"lab/robot.py", ', '"../robot.py", '),
                         ('"main.py", ', ""),
                         ('unittest = "test_robot.py"', 'unittest = "main.py"'),
                         ('expected_stdout = "SNEK\\n"', 'call = "name"\nexpected = 1')):
            with self.subTest(new=new), self.assertRaises(LevelError):
                load_level(write_level(self, LEVEL.replace(old, new, 1)))

    def test_read_only_files_skip_the_construct_rule(self):
        """Only the editable files are checked."""
        places = [place for place, _ in code_fields(load_level(write_level(self)))]
        self.assertIn("wave 1 (build) reference/lab/robot.py", places)
        self.assertFalse(any("test_robot" in place for place in places))


class TestRunningAndGrading(unittest.TestCase):
    """Running several files and testing them."""

    def setUp(self):
        """Load the fixture."""
        self.wave = load_level(write_level(self)).waves[0]

    def test_reference_passes_and_a_missing_guard_fails(self):
        """The test file imports the player's module by itself."""
        right = grade_text(self.wave, 1, self.wave.reference)
        self.assertTrue(right.result.all_passed())
        self.assertEqual(right.result.quality_share(), 1.0)
        wrong = grade_text(self.wave, 1, self.wave.wrong)
        self.assertFalse(wrong.result.checks[0].passed)
        self.assertIn("AssertionError", wrong.result.checks[0].message)
        self.assertEqual(wrong.result.checks[0].error_text, "")

    def test_a_test_file_that_cannot_start_gives_the_real_reason(self):
        """Not "Failed to import test module"."""
        text = "from lab.robot import missing\n" + TEST_FILE
        project = Project(self.wave.reference, {"test_robot.py": text, "lab/__init__.py": ""})
        message = run_check({"unittest": "test_robot.py"}, project).message
        self.assertTrue(message.startswith("test_robot.py could not start. ImportError: cannot import"), message)

    def test_a_failing_test_names_an_exception_the_player_made(self):
        """The class of the player's own exception is shown."""
        broken = ROBOT.replace('    return "SNEK"', "    raise Jam('stuck')") + "\n\nclass Jam(Exception):\n    pass\n"
        files = dict(self.wave.reference, **{"lab/robot.py": broken})
        message = run_check({"unittest": "test_robot.py"}, self.wave.as_project(files)).message
        self.assertEqual(message, "These tests fail: test_name. lab.robot.Jam: stuck")

    def test_read_only_files_come_from_the_level(self):
        """A player's own version of the test file is ignored."""
        files = dict(self.wave.starter, **{"test_robot.py": "print('cheat')"})
        project = self.wave.as_project(files)
        self.assertEqual(project.all_files()["test_robot.py"], TEST_FILE)

    def test_read_only_files_cannot_be_written_by_the_program(self):
        """The runner protects them on disk."""
        project = Project({"main.py": "open('keep.py', 'w')"}, {"keep.py": "X = 1\n"})
        self.assertIn("PermissionError", run_code(project).stderr)

    def test_call_and_rules(self):
        """call imports a module; rules read all files or one."""
        project = self.wave.as_project(self.wave.reference)
        test = {"call": "name", "module": "lab.robot", "expected": "SNEK"}
        self.assertTrue(run_check(test, project).passed)
        self.assertTrue(run_check({"require": ["If"]}, project).passed)
        self.assertFalse(run_check({"require": ["If"], "file": "lab/robot.py"}, project).passed)

    def test_an_error_names_its_file(self):
        """The report points at the file and line."""
        level = load_level(write_level(self))
        files = dict(self.wave.reference, **{"lab/robot.py": "x = 1\ny = z\n"})
        submission = grade_text(self.wave, 1, files)
        state = GameState([level])
        lines, mark = submit_report(level, submission, None, state.progress_for(level))
        self.assertTrue(any("In lab/robot.py:" in line for line in lines))
        self.assertEqual((mark.path, mark.row), ("lab/robot.py", 1))


class TestPlaying(unittest.TestCase):
    """Files in the game: switching, locking, saving."""

    def setUp(self):
        """Start wave 1 of the fixture."""
        self.level = load_level(write_level(self))
        self.state = GameState([self.level])
        handle_line(self.state, "play 1-1")

    def test_file_command_and_read_only(self):
        """:file switches; a read-only file cannot be changed."""
        handle_line(self.state, ":file lab/robot.py")
        handle_line(self.state, "x = 1")
        self.assertIn("x = 1", self.state.wave_code(self.level, 1)["lab/robot.py"])
        handle_line(self.state, ":file test_robot.py")
        self.assertIn("read-only", handle_line(self.state, "x = 2"))
        self.assertEqual(self.state.wave_text(self.level, 1), TEST_FILE)
        self.assertIn("read-only", handle_line(self.state, ":clear"))

    def test_editor_switches_and_refuses_edits(self):
        """The key screen keeps each file's text and reverts edits of a locked one."""
        screen = WaveScreen(None, self.state)
        screen.open()
        screen.press("x")
        screen.sync()
        screen.switch_file("test_robot.py")
        screen.press("x")
        self.assertEqual(screen.editor.text().strip(), TEST_FILE.strip())
        self.assertIn("File", screen.labels())
        screen.switch_file("main.py")
        self.assertIn("x", screen.editor.text())

    def test_save_round_trip_and_old_text_buffer(self):
        """A project buffer is saved per file; a plain text buffer is dropped."""
        handle_line(self.state, "x = 1")
        path = make_temporary_folder(self) / "save.json"
        save_progress(self.state, path)
        loaded = GameState([self.level])
        load_progress(loaded, path)
        self.assertEqual(loaded.buffers, self.state.buffers)
        data = json.loads(path.read_text(encoding="utf-8"))
        data["buffers"]["1-1"]["1"] = "old"
        path.write_text(json.dumps(data), encoding="utf-8")
        load_progress(loaded, path)
        self.assertEqual(loaded.buffers["1-1"], {})


if __name__ == "__main__":
    unittest.main()
