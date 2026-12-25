# Contributor guide

## Rules

- Python 3.12+, standard library only.
- Code must be readable by first-year students: clear names, a docstring on every function and class.
- Work on a branch and open a pull request; never commit to `main`.
- Every change comes with tests, and `python -m unittest` must pass.

## Folders

`engine/` game logic, `render/` drawing, `runner/` runs player code, `grader/` grades it,
`levels/` level packs, `art/` sprites, `tests/`, `tools/` developer scripts.

## Make a level

1. Decide what it teaches in `docs/curriculum.md` and `levels/concepts.toml`. Change both together.
   A level may use only what it and earlier levels list. A world has five levels and a boss.
2. Print the brief: `python tools/level_brief.py 3-2`.
3. Create `levels/w<world>/<id>-<short-name>/level.toml`. Copy the complete example in
   [docs/level-style-guide.md](docs/level-style-guide.md), which also describes every wave and test type.
4. Give every wave a solution that passes and a typical mistake that fails.
5. Check it until it prints `PASS`: `python tools/check_level.py levels/w3/3-2-subroutines-1`.
6. Run `python -m unittest`, then play the level.

A boss is a folder `boss-<world>-<short-name>` with `boss = true`, one wave of kind `boss` and hidden tests.
A new world also needs a name in `render/world_map.py` and changes to the tests and map that count worlds.

## Draw a sprite

1. Make a text file `art/<subject>-<state>.txt`, one character per pixel.
2. Use the colour codes `0`–`9` and `a`–`f` from the palette, and `.` for transparent.
   All rows have the same length. Snek and bosses are 16 x 16, icons 8 x 8.
3. Preview it: `python -m render art/<subject>-<state>.txt`.
4. To use it for a boss, set `sprite = "<file name without .txt>"` in `[level]`.

Follow [docs/art-style-guide.md](docs/art-style-guide.md).

## Fuzz testing

`python tools/fuzz.py --games 100` plays the game with simulated players (Linux with Landlock).
See [docs/design/fuzzing.md](docs/design/fuzzing.md).

## Licence

Contributions are released under the [MIT licence](LICENSE). Do not add course material or
other people's text or art that you may not license this way.
