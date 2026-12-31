"""One thing at a time: an answer can hold several screens, shown one by one.

A command puts PAGE_BREAK between screens. After each screen but the last,
the player presses Enter. "s" skips to the last screen. Any other line also
skips there and is then handled as typed, so nothing the player types is lost.
"""

import textwrap

from render.ansi import split_cells

PAGE_BREAK = "\f"
CONTINUE_PROMPT = "Enter to continue (s skips) > "
SKIP_WORDS = ["s", "skip"]
# Rows of one plain screen: 24, minus the line under it and the prompt.
PLAIN_PAGE_ROWS = 22


def join_screens(screens):
    """Return several screens as one answer."""
    return PAGE_BREAK.join(screens)


def split_screens(text):
    """Return the screens of an answer, without blank lines around each."""
    return [screen.strip("\n") for screen in text.split(PAGE_BREAK)]


def looks_laid_out(line):
    """Return True for code, tables and drawings, whose spaces must stay as they are."""
    if "   " in line.strip() or line.lstrip()[:1] in ["|", "+"] or "\x1b" in line:
        return True
    # An indented line is code, unless it ends like a sentence.
    return line.startswith("    ") and not line.rstrip().endswith((".", "?"))


def wrap_text(text, width):
    """Return `text` with long sentences wrapped to `width`; code and tables are left alone."""
    result = []
    for line in text.split("\n"):
        if len(line) <= width or looks_laid_out(line):
            result.append(line)
            continue
        indent = " " * (len(line) - len(line.lstrip()))
        if line.lstrip().startswith("• "):
            indent = indent + "  "
        # A name with a hyphen, such as progress-report.txt, stays in one piece.
        result.extend(textwrap.wrap(line, width=width, subsequent_indent=indent,
                                    break_on_hyphens=False))
    return "\n".join(result)


def paginate_screen(screen, width, height=PLAIN_PAGE_ROWS):
    """Return `screen`, wrapped to `width`, as pages of at most `height` lines.

    A page ends at a blank line in its second half, if it has one.
    """
    lines = []
    for line in wrap_text(screen, width).split("\n"):
        lines.extend(split_cells(line, width))
    pages = []
    while len(lines) > height:
        cut = height
        for index in range(height, height // 2, -1):
            if not lines[index].strip():
                cut = index
                break
        pages.append("\n".join(lines[:cut]).rstrip("\n"))
        lines = lines[cut:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    pages.append("\n".join(lines))
    return pages
