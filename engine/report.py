"""The progress report: stars and game grades, written to a text file to print."""

from engine.badges import badge_list

# The lowest average best score of each grade.
GRADES = [(89, "A"), (77, "B"), (65, "C"), (53, "D"), (41, "E"), (0, "F")]
TIERS = [("Basic (worlds 1-4)", range(1, 5)), ("Advanced (worlds 5-10)", range(5, 11))]
REPORT_NAME = "progress-report.txt"


def grade_for(score):
    """Return the game grade of an average score from 0 to 100."""
    return next(letter for lowest, letter in GRADES if score >= lowest)


def report_text(state):
    """Return the whole report. A level not yet played counts as 0 in its tier."""
    lines = ["PYTHON BYTES · PROGRESS REPORT", ""]
    for name, worlds in TIERS:
        levels = [level for level in state.levels if level.world in worlds]
        if not levels:
            continue
        progress = [state.progress_for(level) for level in levels]
        average = round(sum(item.best_score for item in progress) / len(levels))
        done = sum(1 for level in levels if level.id in state.cleared)
        stars = sum(item.stars for item in progress)
        lines.append(name)
        lines.append(f"  cleared {done}/{len(levels)} · stars {stars}/{3 * len(levels)}")
        lines.append(f"  average score {average} % · game grade {grade_for(average)}")
        lines.append("")
    earned = [badge for badge, _, done in badge_list(state) if done]
    lines.append("Badges: " + (", ".join(earned) or "none yet"))
    lines.extend(["", "This is a game grade, not a grade from any school."])
    return "\n".join(lines)


def do_report(state, arguments):
    """report - show the progress report and save it as a file."""
    if arguments:
        return "report does not take anything after it. Type just: report"
    text = report_text(state)
    path = state.workspace_root / REPORT_NAME
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    except OSError as error:
        return f"{text}\n\nThe file could not be written: {error}"
    return f"{text}\n\nSaved as {path}"
