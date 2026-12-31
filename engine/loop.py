"""The command loop: read a line, run the command, show the answer, repeat."""

import shutil
import time

from engine.autosave import AutoSaver
from engine.code_mode import prompt_for, show_wave
from engine.commands import do_map, handle_line
from engine.footer import footer_for
from engine.key_screens import MapScreen, is_map_answer
from engine.wave_screen import WaveScreen
from render.ansi import clean, split_cells
from engine.screens import CONTINUE_PROMPT, SKIP_WORDS, split_screens, wrap_text
from engine.screens import paginate_screen

# How long each frame of an animation stays on screen, in seconds.
FRAME_SECONDS = 0.05

# Plain text is wrapped to the window, within these widths.
PLAIN_WIDTH = 80
MIN_WRAP_WIDTH = 40


def move_cursor_up(line_count):
    """Return the escape code that moves the cursor up `line_count` lines.

    The cursor also goes to the start of the line, so the next text is
    written over what was there.
    """
    return f"\x1b[{line_count}F"


def plain_writer(write, width=PLAIN_WIDTH):
    """Return a write function for the plain mode: no control characters, no line too long."""
    def write_plain(text):
        """Clean and wrap `text`, then write it."""
        lines = []
        for line in clean(text).split("\n"):
            lines.extend(split_cells(line, width))
        write("\n".join(lines))

    return write_plain


def show_frames(frames, write, pause):
    """Show an animation: write each frame over the one before it.

    After a frame is written, the cursor is on the line below it. Moving
    up by the frame's number of lines puts it back on the frame's first
    line, so the next frame is drawn in the same place. pause(FRAME_SECONDS)
    is called between frames.
    """
    previous_height = 0
    for frame in frames:
        if previous_height == 0:
            write(frame)
        else:
            pause(FRAME_SECONDS)
            write(move_cursor_up(previous_height) + frame)
        previous_height = len(frame.split("\n"))


def start_text(state):
    """Return the screen to show when the game starts or resumes.

    A player who was typing a wave lands on that wave, with the code they
    had typed. Anyone else starts at the map.
    """
    level = state.find_level(state.current_level)
    if state.coding and level is not None:
        return show_wave(state)
    return do_map(state, [])


def save_and_report(autosaver, write, already_reported):
    """Save now. If it fails, tell the player once; return whether a failure was reported."""
    if autosaver is None:
        return already_reported
    if autosaver.save():
        return False
    if not already_reported:
        write(f"Could not save your progress: {autosaver.last_error}")
    return True


def show_screens(screens, write, read_line, width):
    """Write screens one at a time, waiting for Enter between them.

    A screen too tall for the window is shown as several pages. "s" skips to
    the first page of the last screen; within that screen it turns one page,
    so none of it is lost. Returns a line typed at a pause that
    still has to be handled, or None.
    """
    pages = []
    for screen in screens:
        last_screen_at = len(pages)
        pages.extend(paginate_screen(screen, width))
    number = 0
    while number < len(pages) - 1:
        write(pages[number])
        typed = read_line(CONTINUE_PROMPT)
        word = typed.strip().lower()
        if word == "":
            number = number + 1
        elif word in SKIP_WORDS:
            number = max(number + 1, last_screen_at)
        else:
            write("\n".join(pages[max(number + 1, last_screen_at):]))
            return typed
    write(pages[-1])
    return None


def show_animation(frames, write, pause, read_line, width):
    """Show frames as an animation, then the screens that came with the last one.

    Returns a line typed at a pause that still has to be handled, or None.
    """
    screens = split_screens(frames[-1])
    screens[0] = wrap_text(screens[0], width)
    show_frames(frames[:-1] + [screens[0]], write, pause)
    if len(screens) == 1:
        return None
    typed = read_line(CONTINUE_PROMPT)
    if typed.strip().lower() not in [""] + SKIP_WORDS:
        write(wrap_text(screens[-1], width))
        return typed
    return show_screens(screens[1:], write, read_line, width)


def show_answer(answer, write, pause, read_line=input, width=PLAIN_WIDTH):
    """Show what a command answered: a text, or a list of frames as an animation.

    A list of one frame is a text. Returns a line typed at a pause that still
    has to be handled, or None.
    """
    if isinstance(answer, list):
        if len(answer) > 1:
            return show_animation(answer, write, pause, read_line, width)
        answer = answer[0]
    if answer:
        return show_screens(split_screens(answer), write, read_line, width)
    return None


def plain_width(get_size=shutil.get_terminal_size):
    """Return the width text is wrapped to: the window's, at most 80."""
    columns = get_size((PLAIN_WIDTH, 24))[0]
    return max(MIN_WRAP_WIDTH, min(PLAIN_WIDTH, columns))


def read_one_line(read_line, guard, display, prompt):
    """Read the player's next line: on the last row of the full screen, and guarded against signals."""
    def read_on_display(text):
        """Read through the display, which puts the cursor on the last row."""
        return display.read(read_line, text)

    reader = read_line
    if display is not None:
        reader = read_on_display
    if guard is not None:
        return guard.read_input(reader, prompt)
    return reader(prompt)


def keep_on_the_map(state, map_screen, answer):
    """Return True if `answer` needs no screen of its own: the map shows it.

    That is the map itself, or a short message, which goes under the map.
    Only used in the key-driven mode.
    """
    if map_screen is None or state.coding or not state.running or isinstance(answer, list):
        return False
    if answer == "" or is_map_answer(state, answer):
        return True
    lines = answer.split("\n")
    if len(lines) == 1 and len(answer) <= PLAIN_WIDTH - 2 and "\f" not in answer:
        map_screen.message = answer
        return True
    return False


class GameLoop:
    """One run of the command loop: it reads a line, handles it and shows the answer.

    Attributes:
        failure_reported: True once the player was told that saving fails.
        queued: a command typed at a pause, to handle before reading again.
    """

    def __init__(self, state, read_line, write, pause, guard, autosaver, display):
        """Remember the game, how to talk to the player and how to save."""
        self.state = state
        self.read_line = read_line
        self.write = write
        self.pause = pause
        self.guard = guard
        self.autosaver = autosaver
        self.display = display
        self.width = plain_width()
        self.failure_reported = False
        self.queued = None
        # With a keyboard, the map and the waves are worked with keys instead of typed commands.
        self.map_screen = None
        self.wave_screen = None
        if display is not None and state.slots():
            self.map_screen = MapScreen(display, state)
            self.wave_screen = WaveScreen(display, state, self.save_now)

    def save_now(self):
        """Save while a wave is being edited; say once if that does not work."""
        self.failure_reported = save_and_report(self.autosaver, self.wave_report,
                                                self.failure_reported)

    def wave_report(self, text):
        """Show a save problem in the panel of the wave."""
        self.wave_screen.say("SNEK", text)

    def read(self, prompt):
        """Read one line through the guard and the display."""
        return read_one_line(self.read_line, self.guard, self.display, prompt)

    def present(self, answer):
        """Show an answer; return a line typed at a pause, or None."""
        if keep_on_the_map(self.state, self.map_screen, answer):
            return None
        if self.display is not None:
            return self.display.show(answer)
        if self.state.accessible and isinstance(answer, list):
            # Only the last picture: redrawing confuses screen readers.
            answer = answer[-1:]
        typed = show_answer(answer, self.write, self.pause, self.read, self.width)
        if answer and typed is None and self.state.running:
            self.write(footer_for(self.state))
        return typed

    def quit_command(self):
        """Return the command that quits, after input ended or Ctrl-C."""
        # Start on a fresh line, because the terminal is still on the prompt.
        self.write("")
        return ":quit"

    def next_line(self):
        """Return the next command: queued, chosen on a screen, or typed."""
        if self.queued is not None:
            line, self.queued = self.queued, None
            return line
        playing_keys = self.state.pending is None
        if self.map_screen is not None and not self.state.coding and playing_keys:
            return self.map_screen.next_line()
        if self.wave_screen is not None and self.state.coding and playing_keys:
            return self.wave_screen.run()
        return self.read(prompt_for(self.state))

    def show_first(self, first_answer):
        """Show the answer that comes before the first line is read."""
        if first_answer is None:
            return
        try:
            self.queued = self.present(first_answer)
        except (EOFError, KeyboardInterrupt):
            self.queued = self.quit_command()

    def step(self):
        """Read one command, carry it out, save and show the answer."""
        try:
            line = self.next_line()
        except (EOFError, KeyboardInterrupt):
            line = self.quit_command()
        except OSError:
            # The terminal is gone (the window was closed). Stop.
            self.state.running = False
            return
        combo_before = self.state.combo
        answer = handle_line(self.state, line)
        # Save before showing: a screen may wait at a pause for a long time.
        self.failure_reported = save_and_report(self.autosaver, self.write, self.failure_reported)
        try:
            self.queued = self.present(answer)
            if self.display is not None:
                self.display.after_command(combo_before)
        except (EOFError, KeyboardInterrupt):
            self.queued = self.quit_command()
        except OSError:
            # The terminal is gone (the window was closed). Save and stop.
            self.state.running = False
        if self.guard is not None and self.guard.requested:
            self.state.running = False


def run(state, read_line=input, write=print, save_path=None, pause=time.sleep,
        guard=None, autosaver=None, display=None, first_answer=None):
    """Keep asking for lines until the player quits.

    read_line and write default to input and print. Tests pass in their own
    functions instead, so they can script the player's typing and collect
    what the game shows.

    The game is saved after EVERY line, so closing the window or killing the
    process loses at most the line being typed. Give an `autosaver`, or a
    `save_path` to make one. If saving fails the player is told once and the
    game goes on.

    A command can answer with a list of frames instead of a text; they are
    shown as an animation, with pause between frames.

    `guard` (a ShutdownGuard) makes the loop stop after the current command
    when the system asks the game to stop, and lets a stop signal end the
    waiting for the player's typing. Ctrl-D (end of input) and Ctrl-C quit
    the same way as :quit.

    With a `display` (the full-screen mode) every answer is drawn as a screen
    by the display instead of being written as text.

    `first_answer` is shown before the first line is read. In the plain mode a
    footer follows every answer.
    """
    if autosaver is None and save_path is not None:
        autosaver = AutoSaver(state, save_path)
    loop = GameLoop(state, read_line, write, pause, guard, autosaver, display)
    loop.show_first(first_answer)
    while state.running:
        loop.step()
