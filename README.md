# Python Bytes
 
**Learn Python one byte at a time.**
 
Python Bytes is a retro arcade game that runs in your terminal and teaches you Python. You guide Snek across a pixel-art world map, clear levels by writing code, and fight bosses whose health bar is made of hidden tests.
 
```
 WORLD 1 · BOOT SECTOR                 ★ 7/18   COINS 35
 
   [1-1]★★★ ══ [1-2]★★☆ ══ [1-3]★☆☆ ══ [1-4] ··· ══ [1-5] ══ [BOSS 1]
                              ▲
                             SNEK
```
 
---
 
## What you get
 
- **Real code, real feedback.** You write Python in a built-in editor. The game runs it, tests it and tells you what went wrong in plain language, pointing at the exact spot.
- **A proper arcade loop.** Every level has a short story, quick tips and three waves: fill in, build and debug. Clear them for stars and coins, unlock the next level, and face a boss at the end of each world.
- **Power-ups that teach.** Each level of World 1 unlocks a tool you can use from the map. `memory` draws your variables as boxes and arrows. `calc` shows the order Python evaluates in. `approx` reveals why `0.1 + 0.2` isn't `0.3`.
- **Hints when you're stuck.** Spend coins on a nudge, an outline or a partial solution.
- **It never loses your progress.** The game saves after every line you type. Close the window, pull the plug, come back tomorrow: you continue exactly where you left off.
---
 
## What it teaches
 
### Basic tier (Worlds 1–4): playable now
 
Variables and types, numbers and strings, floating-point pitfalls, decisions, loops, functions, lists, tuples, sets, dictionaries, recursion, exceptions, testing, and reading and writing files.
 
The basic tier follows the learning outcomes of OsloMet's *Introduction to Python Programming*. It also borrows topics from first-year engineering programming at Cambridge and MIT. Python Bytes is an independent project, not official course material.
 
### Advanced tier (Worlds 5–10): playable now
 
Modules, object-oriented and functional programming, state machines, control loops, decorators, generators, design and testing, algorithms, path planning and simulation.
 
The full curriculum is in [`docs/curriculum.md`](docs/curriculum.md).
 
The [player handbook](docs/player-handbook.md) explains the controls, commands and grading. The [contributor guide](CONTRIBUTING.md) shows how to make a level or a sprite.
 
---
 
## Install and play
 
You need **Python 3.12 or newer**. That's all: the game uses only Python's standard library.
 
### Windows
 
1. **Install Python.** Download the latest Python from [python.org/downloads](https://www.python.org/downloads/) and run the installer. Tick **"Add python.exe to PATH"** on the first screen before you click Install.
2. **Get Windows Terminal** if you don't have it. It's free in the Microsoft Store and shows the game's colours properly.
3. **Download the game.** Go to the [Releases page](https://github.com/roscins/python_bytes/releases), download the latest `.zip`, and unzip it somewhere easy, such as your Documents folder.
4. **Start it.** Open the unzipped folder in File Explorer, right-click an empty spot, and choose **Open in Terminal**. Then type:
```
py play.py
```
 
### macOS
 
1. **Install Python.** Download the latest Python from [python.org/downloads](https://www.python.org/downloads/) and run the installer. (If you use Homebrew, `brew install python` works too.)
2. **Download the game.** Go to the [Releases page](https://github.com/roscins/python_bytes/releases), download the latest `.zip`, and double-click it to unzip.
3. **Start it.** Open **Terminal** (press Cmd + Space and type "Terminal"). Type `cd ` with a space after it, drag the unzipped folder into the Terminal window, and press Enter. Then type:
```
python3 play.py
```
 
### Linux
 
If you have Linux, you know.
 
```
git clone https://github.com/roscins/python_bytes.git && cd python_bytes && python3 play.py
```
 
---
 
## Controls
 
| Key | What it does |
| --- | --- |
| Arrow keys | Move around menus, the map and your code |
| Enter | Choose, or start a new line in the editor |
| Tab | Add 4 spaces in the editor |
| Down from the last line | Jump to the buttons under the editor |
| Ctrl + S | Submit your code |
| Ctrl + R | Run your code without submitting |
| Esc | Hide the result panel; press it again to jump to the buttons |
| F1 | Show the result panel again |
| Ctrl + E | Open the command line (power-ups, stats, restart level) |
 
---
 
## Troubleshooting
 
### "python is not recognized" (Windows)
 
Run the installer again, choose **Modify**, and make sure "Add Python to environment variables" is ticked. Or use `py` instead of `python`.
 
### Strange characters or no colours
 
Start the game in simple text-only mode:
 
```
py play.py --plain        # Windows
python3 play.py --plain   # macOS and Linux
```
 
`--accessible` does the same and also turns off animation and time limits, for screen readers.
 
### "Terminal too small"
 
Make the window bigger. The game needs at least 80 × 24 characters.
 
### Starting over
 
Choose **NEW GAME** on the title screen.
 
---
 
## Feedback
 
Found a bug, got stuck on a level, or have an idea? Open an [issue](https://github.com/roscins/python_bytes/issues). Every report helps make the next level better.
 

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
