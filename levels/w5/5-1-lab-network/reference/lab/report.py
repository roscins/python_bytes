"""Build the warning report."""
from lab.checks import is_warning
from lab.maths import total


def build_report(rows):
    """Return the report lines for rows of [name, value, limit] text."""
    lines = []
    excess = []
    skipped = 0
    for name, value_text, limit_text in rows:
        try:
            value = float(value_text)
            limit = float(limit_text)
        except ValueError:
            skipped += 1
            continue
        if is_warning(value, limit):
            lines.append(f"WARN {name} {value:.1f}")
            excess.append(value - limit)
    # The summary goes last
    lines.append(f"EXCESS {total(excess):.1f}")
    lines.append(f"SKIPPED {skipped}")
    return lines
