"""Part of Python Bytes: how printed output is compared."""


def normalise_output(text):
    """Make line endings and trailing space not matter."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)
