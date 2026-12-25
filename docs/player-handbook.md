# Player handbook

## Install and start

You need Python 3.12 or newer and a terminal of at least 80 x 24. There is nothing else to install.

    python play.py

Optional: `pip install -e .` adds the command `python-bytes`.

| Option | What it does |
| --- | --- |
| `--plain` | Line by line, no colour, no full screen, ASCII boxes |
| `--accessible` | Plain mode with no animation and no time limits, for screen readers |
| `--save PATH` | Uses another save file (default `~/.python-bytes/save.json`) |

Plain mode is also used when the output is not a terminal or `NO_COLOR` is set.

## The game

The title screen offers CONTINUE, NEW GAME, EXAM MODE (once you have cleared something) and QUIT.
The game saves after every line you type. NEW GAME keeps your old save as `save.json.old`.

There are ten worlds: 1–4 are the Basic tier, 5–10 the Advanced tier. Each world has five levels and a boss.
A level opens when you clear the one before it. A level shows a story with working code, short tips,
and then its waves: fill in blanks, build a program, and predict or fix code. Some waves ask questions,
ask you to review code, or ask for a short written note.

## Controls

On the map, Left and Right move Snek, Enter plays, and `:` opens a command line.

| In a wave | Key |
| --- | --- |
| Submit | Ctrl-S |
| Run without grading | Ctrl-R |
| Buy a hint | Ctrl-T |
| Undo | Ctrl-Z |
| Back to the map | Ctrl-O |
| All keys | Ctrl-G |
| One command (`where`, `wave 2`, a power-up, a line of Python) | Ctrl-E |
| Turn the panel / show it again | PgUp, PgDn / F1 |

Down from the last line, or Esc, goes to the buttons.

In plain mode you type code line by line. Commands in a wave start with a colon:
`:submit`, `:run`, `:show`, `:undo`, `:clear`, `:edit`, `:ins`, `:del`, `:file`, `:wave`, `:hint`, `:map`, `:help`.

## Commands at the map

| Command | What it does |
| --- | --- |
| `play 1-1` | Starts a level |
| `stats` | Levels cleared and stars |
| `codex`, `codex word` | What you have learned |
| `badges` | Your badges |
| `shop`, `buy cyan`, `wear moss` | New colours for Snek; looks only |
| `report` | Shows your progress report and saves it as `workspace/progress-report.txt` |
| `credits` | The ending, after the last boss |
| `quit` | Leaves the game |

In a wave, `where` saves your code to a file you can open in an editor.
Some levels give a power-up when cleared: `explain`, `memory`, `calc`, `approx` or `read`.

## How grading works

A level is **cleared** when every test of every wave has passed. From World 3, a level with a build wave
also needs at least half of the code-quality rules (names, indentation, comments, docstrings).

The **level score** decides the stars. It weights fill-in 20, build 50, debug 15 and code quality 15.

| Stars | Needs |
| --- | --- |
| 1 | 70 % |
| 2 | 85 % |
| 3 | 100 %, full code quality and no hints |

- Your best result counts, and you may replay as often as you like.
- A predict or question wave shows its answer after 3 wrong tries, and then counts half.
- You start with 10 coins. Passing a wave on the first try gives 5, and full code quality gives 5.
- Each wave has three hints, costing 5, 15 and 30 coins.
- XP rewards a better score, times 1.5 after 3 first-try waves in a row and times 2 after 5.

**Bosses** have one task and hidden tests; each test you pass takes a block of the boss's health.
You have three lives and a time limit. Losing restarts the fight only.

**Exam mode** asks up to 10 questions in 10 minutes from the worlds you have finished
(before that, from your cleared levels). Besides the predict and question waves of your levels,
it draws predict, trace ("what is this value after each pass?") and "why?" questions from a bank that
follows the MEK3100 course weeks. Nothing is saved.

## Game grade

`report` gives each tier a **game grade** from the average best score of its levels
(a level not played counts 0): A from 89, B from 77, C from 65, D from 53, E from 41, otherwise F.
It is a game grade, not a grade from any school.

There is no leaderboard: the game keeps only your own personal bests, on your computer.

## If something is wrong

- The screen looks broken: start with `--plain`.
- The save is damaged: NEW GAME sets it aside as `.broken`.
- Your code runs on your own computer. The game stops endless loops, but it is not a security sandbox.
