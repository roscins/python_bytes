"""A very small terminal emulator: enough to see what the game's escape codes draw."""

import re
import unicodedata

TOKEN = re.compile(r"\x1b\[([?0-9;]*)([@-~])|\x1b.|.", re.DOTALL)
# The game is built for this many columns.
GAME_WIDTH = 80


def cell_width(character):
    """Return how many cells a character takes: 0, 1 or 2."""
    if unicodedata.category(character) in ("Mn", "Me", "Cf"):
        return 0
    if unicodedata.east_asian_width(character) in "WF":
        return 2
    return 1


class Screen:
    """The terminal's cells, cursor and modes.

    Attributes:
        overflow: a row that was drawn past column 80 on the full screen, or None.
        alternate: True while on the alternate screen.
        cursor_hidden: True after the cursor was hidden.
    """

    def __init__(self, columns=80, rows=24):
        """Start empty."""
        self.columns, self.rows = columns, rows
        self.overflow = None
        self.alternate = False
        self.cursor_hidden = False
        self.pending = ""
        self.clear()

    def clear(self):
        """Empty every cell."""
        self.cells = {}
        self.row = 0
        self.column = 0
        # True after a move to a row. The game moves to every row it draws;
        # typed text that the terminal echoes does not.
        self.positioned = False
        # True right after a move to the top left corner.
        self.homed = False

    def resize(self, columns, rows):
        """Change the window size."""
        self.columns, self.rows = columns, rows
        self.clear()

    def line(self, row):
        """Return the text of one row."""
        cells = self.cells.get(row, {})
        if not cells:
            return ""
        return "".join(cells.get(column, " ") for column in range(max(cells) + 1))

    def text(self):
        """Return the whole screen as text."""
        return "\n".join(self.line(row) for row in range(self.rows))

    def broken_boxes(self):
        """Return the rows that start a box but do not close it at column 80."""
        broken = []
        for row in range(self.rows):
            cells = self.cells.get(row, {})
            if cells.get(0) in ("│", "┌", "└") and cells.get(GAME_WIDTH - 1) not in ("│", "┐", "┘"):
                broken.append(self.line(row))
        return broken

    def feed(self, text):
        """Draw `text`."""
        text = self.pending + text
        self.pending = ""
        # Keep an unfinished escape code for the next piece.
        start = text.rfind("\x1b")
        if start >= 0 and re.fullmatch(r"\x1b(\[[?0-9;]*)?", text[start:]):
            text, self.pending = text[:start], text[start:]
        for match in TOKEN.finditer(text):
            if match.group(2):
                self.control(match.group(1), match.group(2))
            elif len(match.group(0)) == 1:
                self.put(match.group(0))

    def control(self, parameters, letter):
        """Carry out one CSI code."""
        numbers = [int(part) for part in parameters.lstrip("?").split(";") if part.isdigit()]
        if parameters.startswith("?"):
            if numbers == [1049]:
                self.alternate = letter == "h"
                self.clear()
            elif numbers == [25]:
                self.cursor_hidden = letter == "l"
        elif letter == "H":
            self.row = (numbers[0] if numbers else 1) - 1
            self.column = (numbers[1] if len(numbers) > 1 else 1) - 1
            self.positioned = True
        elif letter == "J":
            self.cells = {}
            # "Home, then clear" is the line editor's Ctrl-L, after which it
            # draws the typed line again. The game clears first, then moves.
            if self.homed:
                self.positioned = False
        elif letter == "K":
            cells = self.cells.get(self.row, {})
            for column in [c for c in cells if c >= self.column]:
                del cells[column]
        elif letter == "F":
            self.row = max(0, self.row - (numbers[0] if numbers else 1))
            self.column = 0
        self.homed = letter == "H" and not parameters

    def put(self, character):
        """Write one character at the cursor."""
        self.homed = False
        if character == "\r":
            self.column = 0
        elif character == "\n":
            self.column = 0
            self.positioned = False
            self.row = self.row + 1
            if self.row >= self.rows:
                self.row = self.rows - 1
                self.cells = {row - 1: cells for row, cells in self.cells.items() if row > 0}
        elif character == "\b":
            self.column = max(0, self.column - 1)
        elif character.isprintable():
            width = cell_width(character)
            if width == 0:
                return
            cells = self.cells.setdefault(self.row, {})
            cells[self.column] = character
            if width == 2:
                cells[self.column + 1] = ""
            self.column = self.column + width
            # Only full-screen rows that are not the typed-command row count.
            if (self.alternate and self.positioned and self.column > GAME_WIDTH and self.columns >= GAME_WIDTH
                    and self.row < self.rows - 1):
                self.overflow = self.line(self.row)
