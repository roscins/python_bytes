# Python Bytes

**Stop watching tutorials. Start beating bosses.**

Python Bytes is a retro arcade game in your terminal that teaches you Python by making you write it. Guide Snek across a pixel-art world map, clear levels with real code, and take down bosses whose health bar is made of hidden tests.

```
 WORLD 1 · BOOT SECTOR                 ★ 7/18   COINS 35

   [1-1]★★★ ══ [1-2]★★☆ ══ [1-3]★☆☆ ══ [1-4] ··· ══ [1-5] ══ [BOSS 1]
                              ▲
                             SNEK
```

**10 worlds · 50 levels · 10 boss fights · nothing to install but Python**

## Why you'll keep playing

- **You write code from level one.** Fill in the blanks, build programs, predict what code does and fix what's broken, all in the built-in editor.
- **Feedback you can use.** The game runs your code, tests it and explains what went wrong in plain language.
- **Bosses that fight back.** One task, hidden tests, three lives and a clock.
- **Power-ups that show how Python thinks.** `memory` draws your variables as boxes and arrows, `calc` shows the order of evaluation, and `approx` reveals why `0.1 + 0.2` isn't `0.3`.
- **Stars, coins, badges and combos.** Chase three stars, buy hints when you're stuck, or spend your coins on new colours for Snek.
- **Built for exam season.** Exam mode gives you up to 10 questions in 10 minutes, and `report` shows how you're doing.
- **Your progress is safe.** The game saves after every line you type.

## From `print` to path planning

| Tier | Worlds | You learn |
| --- | --- | --- |
| Basic | 1–4 | Variables, numbers, strings, decisions, loops, functions, collections, recursion, exceptions, testing, files |
| Advanced | 5–10 | Modules, object-oriented and functional programming, state machines, control loops, decorators, generators, algorithms, path planning, simulation |

The basic tier follows the learning outcomes of OsloMet's *Introduction to Python Programming* and borrows topics from first-year engineering programming at Cambridge and MIT. Python Bytes is an independent project, not official course material. See the [full curriculum](docs/curriculum.md).

## Play now

You need **Python 3.12 or newer** and a terminal of at least 80 × 24. No packages, no accounts.

```
git clone https://github.com/roscins/python_bytes.git
cd python_bytes
python3 play.py
```

On Windows, type `py play.py` instead (Windows Terminal shows the colours best).

| Option | What it does |
| --- | --- |
| `--plain` | Line by line, no colour. Use it if the screen looks wrong |
| `--accessible` | Plain mode without animation or time limits, for screen readers |

The [player handbook](docs/player-handbook.md) covers controls, commands and grading.

> Your code runs on your own computer. The game stops endless loops, but it is not a security sandbox.

## Make it yours

The whole game is standard-library Python, written to be read by first-year students. The [contributor guide](CONTRIBUTING.md) shows how to make a level or a sprite.

```
python3 -m unittest tests.test_readme    # one test module
python3 tools/fuzz.py --games 100        # simulated players (Linux)
```

Found a bug or got stuck? Open an [issue](https://github.com/roscins/python_bytes/issues).

[MIT licence](LICENSE)
