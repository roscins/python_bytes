"""Part of Python Bytes: how printed output is compared."""


def normalise_output(text):
    """Return `text` without spaces at the ends of lines or blank lines at the end.

    Output is compared after this, so an invisible trailing space or a
    missing last new line never fails a player.
    """
    lines = []
    for line in text.splitlines():
        lines.append(line.rstrip())
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)
