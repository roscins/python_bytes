"""Draw a floor grid and a path on it, for the route-finding levels.

A grid is a list of rows of the same length: "#" is a wall, "S" the start,
"G" the goal and "." open floor. A path is a list of [row, column] cells.
"""

from render.ansi import RESET

# The colour of each kind of cell, and its letter in plain mode.
COLOURS = {"#": "\x1b[90m", ".": "\x1b[37m", "*": "\x1b[93m", "S": "\x1b[92m", "G": "\x1b[95m"}
BLOCKS = {"#": "██", ".": "··", "*": "▓▓", "S": "S ", "G": "G "}


def path_lines(grid, path, color):
    """Return the lines that show `grid` with `path` marked on it.

    Start and goal keep their own marks.
    """
    on_path = {(row, column) for row, column in path}
    lines = []
    for row, cells in enumerate(grid):
        shown = []
        for column, cell in enumerate(cells):
            if cell == "." and (row, column) in on_path:
                cell = "*"
            shown.append(COLOURS[cell] + BLOCKS[cell] + RESET if color else cell)
        lines.append("    " + ("" if color else " ").join(shown))
    return lines
