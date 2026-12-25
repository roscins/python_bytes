"""The Codex: every concept the player has learned, with its tip. A revision sheet."""

from render.ansi import clean


def codex_entries(state):
    """Return (level id, concept, tip) for every concept of the cleared levels."""
    entries = []
    for level in state.levels:
        if level.id in state.cleared:
            entries.extend((level.id, concept, tip)
                           for concept, tip in zip(level.new_concepts, level.tips))
    return entries


def do_codex(state, arguments):
    """codex [word] - list what has been learned, or only what mentions the word."""
    entries = codex_entries(state)
    if not entries:
        return "The Codex is empty. Clear a level to fill it."
    word = clean(" ".join(arguments)).lower()
    if not word:
        lines = [f"CODEX · {len(entries)} concepts", ""]
        lines.extend(f"  {level_id:<5} {concept}" for level_id, concept, _ in entries)
        lines.extend(["", "Type codex <word> to read the tips that mention it."])
        return "\n".join(lines)
    found = [entry for entry in entries if word in f"{entry[1]} {entry[2]}".lower()]
    if not found:
        return f"Nothing in your Codex mentions {word!r}."
    lines = [f"CODEX · {word}"]
    for level_id, concept, tip in found:
        lines.extend(["", f"{level_id} · {concept}", f"  {tip}"])
    return "\n".join(lines)
