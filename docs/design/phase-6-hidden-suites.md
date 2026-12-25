# D2: hidden test suites

A wave can be graded by tests the player cannot see.

## Format
`[[wave.test]] hidden = "test_x.py"` reads `tests/test_x.py` in the level folder.

## Choices made (recommended option, not waiting for approval)
1. One check per test method, named by its docstring. The alternative, one check per suite, would give a boss one block of health for a whole file.
2. Each method runs on its own (`python -m unittest test_x.Class.test_method`), so no result parsing is needed. It costs one process per method.
3. A failure shows the name and the last exception line, not the test's source.
4. After one timeout the other hidden tests are not run.
5. The suite is copied into the run folder only while grading. A program could read it there; this is not a security boundary.
6. Visible read-only tests (`unittest = ...`) stay as they are.

## Files
`engine/level_pack.py`, `grader/checks.py`, `grader/wave_grader.py`, `docs/level-style-guide.md`, `tests/test_hidden_suites.py`.
