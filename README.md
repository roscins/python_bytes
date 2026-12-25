# python_bytes
A terminal game that teaches Python, in pixel art. You wake Snek, a robot snake, by writing code:
ten worlds of levels and bosses, from `print()` to path finding and scheduling.

- [Player handbook](docs/player-handbook.md): controls, commands and grading
- [Contributor guide](CONTRIBUTING.md): make a level or a sprite
- [MIT licence](LICENSE)

## Play

You need Python 3.12 or newer and a terminal. From this folder:

    python play.py

That is all: the game opens full screen with a title (press Enter), then CONTINUE,
NEW GAME or QUIT. Menus and the map are worked with the arrow keys and Enter. It saves after every line you type, so closing the window never
loses your work, and your terminal comes back as it was when you leave.

Needs a window of at least 80 x 24. `python play.py --plain` is the plain look (no
colour, no animation, no full screen, ASCII boxes): use it with a screen reader, in a
log, or when something looks wrong. It is also used when the output is not a
terminal, and when the `NO_COLOR` variable is set.
`python play.py --accessible` is plain mode without animation or time limits.

Optional: `pip install -e .` adds a `python-bytes` command that does the same.
Your save is `~/.python-bytes/save.json` (`--save PATH` changes it).

Inside a level you write code in an editor: arrows move, Ctrl-S submits, Ctrl-R
runs, and Down from the last line reaches the buttons. Ctrl-G lists every key, and
Ctrl-E takes a typed word (a power-up, `stats`, a line of Python). On the map, press
`:` to type a command. A level is cleared when every wave is passed
(from World 3 the code quality counts too).

In `--plain` you type code line by line, and commands start with a colon (`:submit`,
`:run`, `:undo`, `:edit`, `:help` ...).

## Tests

    python -m unittest
    python tools/fuzz.py --games 100     # a quick fuzz run (about 4 minutes)

## Fuzz testing

`tools/fuzz.py` plays the game with simulated players (speedrunner, struggler,
chaos monkey, quitter, explorer, window resizer) in line mode and through a
pseudo-terminal, and checks after every step that nothing broke. It needs Linux
with Landlock: the kernel then forbids each game to write outside its own
temporary folder, so your files are safe.

    python tools/fuzz.py                      # 1000 games
    python tools/fuzz.py --first-seed 5000    # 1000 other games
    python tools/fuzz.py --seed 4711          # replay one game and show what happened
    python tools/fuzz.py --replay fuzz-out/4711-width.json   # replay the shortened steps

The result is in `fuzz-report.md`, the shortened steps of each failure in
`fuzz-out/`. Neither is committed. See `docs/design/fuzzing.md`.
