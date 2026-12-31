"""Start the game with: python play.py  (or python -m engine)"""

import argparse
import os
import sys
import time
from pathlib import Path

from engine.exam import fit_screen, run_exam
from engine.autosave import AutoSaver
from engine.editor import MAX_TYPED_LETTERS
from engine.game_state import GameState
from engine.level_pack import LevelError, load_levels
from engine.screens import join_screens
from engine.tutorial import tutorial_text
from engine.loop import plain_writer, run, start_text
from engine.save_file import DEFAULT_SAVE_PATH, load_progress, set_aside_broken_save
from engine.key_display import KeyDisplay
from engine.key_screens import PLAIN, title_menu, wait_for_window_keys
from engine.keys import keyboard_available, make_keyboard
from engine.shutdown import GameInterrupted, ShutdownGuard, install_windows_close_handler
from engine.terminal import (
    default_write,
    enable_line_editing,
    enable_virtual_terminal,
    libedit_problem,
    supports_truecolor,
    terminal_size,
)
from engine.title import NEW, QUIT, ask_title, inspect_save, keep_old_save, EXAM
from engine.workspace import WORKSPACE_FOLDER
from grader.progression import CONCEPTS_FILE, load_curriculum

# The levels folder, found from this file's folder so it works from anywhere.
LEVELS_FOLDER = Path(__file__).parent.parent / "levels"


def load_game_curriculum(concepts_file, levels):
    """Read levels/concepts.toml and check that every level pack is listed in it.

    Returns the Curriculum, or None if `concepts_file` is None (the map is
    then made of the level packs alone). Raises ValueError, with a message
    for the player, if the file cannot be read or a pack is not in it.
    """
    if concepts_file is None:
        return None
    try:
        curriculum = load_curriculum(concepts_file)
    except (OSError, ValueError, KeyError) as error:
        raise ValueError(f"cannot read {concepts_file}: {error}") from error
    for level in levels:
        if curriculum.find(level.id) is None:
            raise ValueError(f"level {level.id} is not listed in {concepts_file}")
    return curriculum


def write_line(text):
    """Print a line and push it out at once, so a program reading our output sees it."""
    print(text, flush=True)


def capped_reader(read_line, warn=None):
    """Return read_line that keeps only the first MAX_TYPED_LETTERS of a line.

    `warn` is called with a message when something was cut off.
    """
    def read_capped(prompt=""):
        """Read one line and cut it if it is too long."""
        line = read_line(prompt)
        if len(line) > MAX_TYPED_LETTERS and warn is not None:
            warn(f"Only the first {MAX_TYPED_LETTERS} letters of that line were kept.")
        return line[:MAX_TYPED_LETTERS]

    return read_capped


def make_real_display(state):
    """Return a KeyDisplay for the real terminal, or None if it cannot do full screen.

    A Windows console that cannot be switched to colour codes, or input that
    is not a terminal, gets the plain mode.
    """
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return None
    if not enable_virtual_terminal():
        return None
    return KeyDisplay(state, default_write, make_keyboard(), size=terminal_size, sleep=time.sleep,
                      truecolor=supports_truecolor())


def hold_exam(pool, read_line, write, display=None, timed=True):
    """Run exam mode on the plain or the full screen, then wait for Enter.

    `timed` is False in accessible mode, which has no time limits.
    """
    def ask(screen):
        """Show a question and return the typed line."""
        if display is None:
            # An empty screen: the question is already on the screen.
            if screen:
                write(screen)
            try:
                return read_line("> ")
            except EOFError:
                # Ctrl-D leaves the cursor on the prompt: the result starts on a new line.
                write("")
                raise
        display.buttons = None
        body, status, footer = fit_screen(screen, display.height())
        display.draw(body, status, footer)
        return display.read(display.read_line, "> ")

    def show(screen):
        """Show the result until the player goes on."""
        if display is None:
            write(screen)
            try:
                read_line("Press Enter to go back. ")
            except EOFError:
                pass
        else:
            display.browse(display.pages_of(screen), footer="Enter back to the title")

    run_exam(pool, ask, show, timed=timed, redraw=display is not None)


def choose_how_to_start(state, info, save_path, read_line, write, plain, display=None):
    """Show the title screen and set the game up as the player chose.

    Returns "play" to start the command loop, or "quit". A save that cannot
    be read is never deleted: it is set aside as .broken (or kept as .old
    for a new game over a good save).
    """
    while True:
        if display is not None:
            choice = title_menu(display, info)
        else:
            choice = ask_title(info, read_line, write, plain)
        if choice != EXAM:
            break
        hold_exam(info.exam_pool, read_line, write, display, timed=not state.accessible)
    if choice == QUIT:
        return "quit"
    if choice == NEW:
        if info.status == "ok":
            keep_old_save(save_path)
        elif info.status == "damaged":
            write(f"The damaged save was moved to {set_aside_broken_save(save_path)}")
        return "play"
    load_progress(state, save_path)
    return "play"


def load_game(levels_folder, concepts_file, workspace_root, write):
    """Return a new GameState with every level, or None after saying why not."""
    try:
        levels = load_levels(levels_folder)
        curriculum = load_game_curriculum(concepts_file, levels)
    except (OSError, ValueError, LevelError) as error:
        write(f"Cannot load the levels: {error}")
        return None
    return GameState(levels, workspace_root, curriculum)


def choose_screen(state, plain, display_factory):
    """Return (the full-screen display or None for plain mode, True to quit).

    A window too small for the full screen lets the player pick.
    """
    state.plain = plain
    if display_factory is not None:
        display = display_factory(state)
    elif not plain:
        display = make_real_display(state)
    else:
        display = None
    if display is None:
        return None, False
    choice = wait_for_window_keys(display.keys, display.size, display.raw_write)
    if choice == QUIT:
        return None, True
    if choice == PLAIN:
        state.plain = True
        state.color = False
        return None, False
    state.plain = False
    state.color = True
    state.keys = True
    return display, False


def run_game(levels_folder=LEVELS_FOLDER, save_path=DEFAULT_SAVE_PATH,
             workspace_root=WORKSPACE_FOLDER, concepts_file=CONCEPTS_FILE,
             read_line=input, write=write_line, plain=False, install_signals=True,
             pause=time.sleep, color=None, display_factory=None, accessible=False):
    """Load the levels, show the title screen, run the game, and return an exit code.

    levels/concepts.toml (`concepts_file`) lists every level of the game, so
    the map can show levels that are not written yet. Pass None to show only
    the level packs. `workspace_root` is only used by the :where command.

    `plain` means no box characters. `color` colours the player's code; it is
    on unless the game is plain or the NO_COLOR variable is set (see
    no-color.org), and tests pass it explicitly.

    Unless `plain`, the game runs full screen on a real terminal (see
    engine/display.py). `display_factory(state)` makes the display (tests give
    one on a fake terminal). The terminal is always put back when the game ends, also after
    an error or a stop signal.

    The game saves after every typed line. When the system asks the game to
    stop (Ctrl-C, kill, a closed terminal) the game saves and leaves with the
    exit code 128 + the signal number.
    A broken level stops the game, because it is a mistake in the game
    itself. A broken save does not: it is set aside and the game starts
    fresh. A save that cannot be opened at all stops the game.
    """
    state = load_game(levels_folder, concepts_file, workspace_root, write)
    if state is None:
        return 1
    state.accessible = accessible
    state.color = wants_color(plain) if color is None else color
    display, wants_to_quit = choose_screen(state, plain, display_factory)
    if wants_to_quit:
        return 0
    if state.plain:
        write = plain_writer(write)
    # The full screen has no free row for the warning: it just cuts.
    read_line = capped_reader(read_line, warn=write if display is None else None)
    return play_guarded(state, save_path, read_line, write, pause, display, install_signals)


def wants_color(plain):
    """Return True if code is coloured by default: not in plain mode, and NO_COLOR is not set."""
    return not plain and "NO_COLOR" not in os.environ


def play_guarded(state, save_path, read_line, write, pause, display, install_signals):
    """Play with autosave and stop signals; put everything back at the end; return the exit code."""
    guard = ShutdownGuard()
    autosaver = AutoSaver(state, save_path)
    close_handler = None
    if install_signals:
        guard.install()
        # Windows has no SIGHUP: this is how closing the window reaches us.
        # The variable keeps the handler alive until the game ends.
        close_handler = install_windows_close_handler(autosaver.save)
    try:
        return play_session(state, autosaver, guard, read_line, write, state.plain, pause, display)
    except GameInterrupted as stop:
        autosaver.save()
        return stop.code
    finally:
        if display is not None:
            display.stop()
        guard.restore()
        state.close()
        del close_handler


def open_display(display, guard, read_line):
    """Start the full screen with the logo; return the function that shows text on it."""
    display.read_line = lambda prompt: guard.read_input(read_line, prompt)
    display.guard = guard
    display.start()
    display.show_title()
    return display.show


def say_goodbye(display, write):
    """Leave the full screen, if it is on, and say goodbye there."""
    if display is not None:
        display.stop()
        write("Goodbye, technician.")


def play_session(state, autosaver, guard, read_line, write, plain, pause, display=None):
    """The part of run_game that happens after the levels are loaded.

    With a display, everything the game says is drawn as a screen, and the
    title starts with the logo animation.
    """
    save_path = autosaver.path
    info = inspect_save(save_path, state.levels, state.curriculum)
    say = write
    if display is not None:
        display.saved_state = info.state
        say = open_display(display, guard, read_line)
    try:
        how = choose_how_to_start(
            state, info, save_path, lambda prompt: guard.read_input(read_line, prompt),
            say, plain, display)
    except EOFError:
        # Ctrl-D on a screen before the game starts.
        how = "quit"
    except OSError as error:
        # The file is there but cannot be opened, for example because of its
        # permissions. Moving it would fail too, so the game stops.
        if display is not None:
            display.stop()
        write(f"Cannot open your save file: {error}")
        return 1
    if how == "quit":
        say_goodbye(display, write)
        return 0
    if display is not None:
        display.saved_state = None
    first = start_text(state)
    # A brand new player (no save at all) gets the tutorial first.
    if info.status == "none":
        first = join_screens([tutorial_text(state.keys), first])
    autosaver.save()
    run(state, read_line, write, pause=pause, guard=guard, autosaver=autosaver, display=display,
        first_answer=first)
    autosaver.save()
    say_goodbye(display, write)
    return 0


def parse_arguments(argv):
    """Read the command line: --plain and --save PATH."""
    parser = argparse.ArgumentParser(prog="python play.py", description="Python Bytes: learn Python by playing.")
    parser.add_argument("--plain", action="store_true",
                        help="plain text: no box characters (for screen readers and logs)")
    parser.add_argument("--accessible", action="store_true",
                        help="plain text, no animation and no time limits")
    parser.add_argument("--save", default=str(DEFAULT_SAVE_PATH), metavar="PATH",
                        help="where the game is saved (default: %(default)s)")
    return parser.parse_args(argv)


def wants_plain(arguments, environment=os.environ, is_terminal=None,
                enable_colour_codes=enable_virtual_terminal):
    """Return True if the plain look is wanted: --plain, output that is not a terminal, or NO_COLOR.

    It is also used when the terminal cannot understand colour codes (an old
    Windows console that cannot be switched, see engine/terminal.py).

    NO_COLOR (see no-color.org) asks programs not to use colour; the full-screen
    game is built on colour, so it then runs in the plain mode.
    """
    if is_terminal is None:
        is_terminal = sys.stdout.isatty() and sys.stdin.isatty()
    if arguments.plain or not is_terminal or "NO_COLOR" in environment:
        return True
    return not enable_colour_codes()


def make_output_safe(streams=None):
    """Switch output to UTF-8 if its encoding cannot write the stars.

    Redirected output on Windows is often cp1252, which has no star.
    """
    for stream in (sys.stdout, sys.stderr) if streams is None else streams:
        try:
            "★☆·".encode(stream.encoding or "utf-8")
        except UnicodeEncodeError:
            stream.reconfigure(encoding="utf-8", errors=stream.errors)


def main(argv=None):
    """Start the game from the command line (python play.py) and return the exit code."""
    make_output_safe()
    arguments = parse_arguments(sys.argv[1:] if argv is None else argv)
    problem = libedit_problem()
    if problem is not None:
        print(problem, file=sys.stderr)
        return 1
    enable_line_editing()
    # Without single keys (an unusual terminal) the plain line mode is used.
    plain = arguments.accessible or wants_plain(arguments) or not keyboard_available()
    return run_game(save_path=Path(arguments.save), plain=plain, accessible=arguments.accessible)


if __name__ == "__main__":
    sys.exit(main())
