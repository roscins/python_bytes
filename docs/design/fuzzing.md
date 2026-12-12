# Design: fuzz testing

Goal: play the game 1000 times by machine, report what breaks, fix it.
Standard library only. Fuzz output is never committed.

## Files

| File | Holds |
|---|---|
| `tools/fuzz.py` | command line, multiprocessing pool, report |
| `tools/fuzzing/players.py` | the seeded players: each makes a list of steps |
| `tools/fuzzing/child.py` | starts the game inside the game process |
| `tools/fuzzing/landlock.py` | forbids writes outside the game's folder |
| `tools/fuzzing/drivers.py` | line mode (pipes), key mode (pty), timeouts, kill, resize |
| `tools/fuzzing/screen.py` | a small terminal emulator for the output the game writes |
| `tools/fuzzing/invariants.py` | the checks |
| `tools/fuzzing/shrink.py` | cuts a failing step list down (delta debugging) |
| `tests/test_fuzz_*.py` | tests of the harness itself |

`fuzz-report.md` and `fuzz-out/` go in `.gitignore`.

## How a game runs

- `child.py` calls the real `run_game` with a temporary save, workspace and
  `HOME`. It wraps the input functions so that, each time the game waits for
  input, it reports "ready" on a separate pipe. So the harness never guesses
  with sleeps, and the game's own code is not changed for the fuzzer.
- A step is one of: line, key bytes, resize, kill(signal), relaunch.
- Limits: 5 s per step (a step that runs player code gets 5 s per program the
  wave runs), 60 s per game. The speedrunner plays 24 packs, so it gets 300 s.
  Over the limit is a HANG.
- The child has a memory limit, so a huge output cannot take the machine down.
- Modes: seeds split evenly between line mode and key mode. Key mode is
  skipped on Windows. The window resizer is key mode only.

## Players

Chosen from the seed: speedrunner, struggler, chaos monkey, quitter,
explorer, resizer. "24 levels and bosses" is read as the 24 level packs
(20 levels and 4 bosses).

Submitted code is run on your real machine. Hostile snippets therefore come
from a fixed, reviewed list (loops, huge output, deep recursion, `input()`,
a child process, a write outside the folder, aimed only at a canary file in
the game's temporary folder). Random mutations are made only from reference
solutions.

## Invariants

| Invariant | Checked by |
|---|---|
| no traceback | game's stderr, and the screen outside the player's own error text |
| no hang | step and game limits |
| terminal restored | pty settings and alternate screen compared after every exit but SIGKILL |
| save parses, never goes back | load after every step; `cleared`, best wave scores and XP only grow, except after NEW GAME or restart |
| kill and CONTINUE | level, wave and code equal those saved at the last "ready" |
| fits the width, no escape codes in `--plain` | screen emulator (key mode), raw bytes (plain) |
| sandbox and time limit | canary file unchanged; no process left in the game's process group |

## Reproducing and report

- `python tools/fuzz.py --seed 4711` rebuilds the same steps. Kills and
  resizes happen at step numbers, not at clock times. A kill in the middle of
  a save can still differ from run to run; the report marks a failure that did
  not happen again as "flaky".
- `--games N`, `--first-seed S` (new seeds for each round), `--jobs J`.
- Failures are grouped by invariant + top stack frame or screen pattern.
  Shrinking has a time budget per group. The report is at most 60 lines.

## Delivery

PR 1: harness, its tests, how to run it, and a 100-game run in the test
instructions (README). Later PRs: fixes by area, each with a regression test
that fails before the fix. Rounds stop after two clean ones or five.

## Decided

- Outside writes by player code are listed as design items, not failures.
  Leftover child processes are killed.
- The fuzzer never generates code that deletes, moves or overwrites files. Each
  game has HOME and cwd in its own temporary folder, and Landlock forbids writes
  anywhere else.
- The width rule covers the game's own text; player output and echoed code are
  wrapped or clipped inside their panel, and box borders stay intact.
