"""Suggest the command a mistyped word was meant to be."""

import difflib

# Every command, and the ones that only exist with a colon (see engine/commands.py).
MAP_WORDS = ["help", "map", "stats", "play", "submit", "hint", "shop", "buy", "wear", "badges",
             "codex", "report", "credits", "where", "quit"]
CODE_WORDS = MAP_WORDS + ["show", "undo", "clear", "edit", "ins", "del", "file", "wave", "run",
                          "cancel"]
CLOSENESS = 0.7


def closest(word, words):
    """Return the word of `words` that `word` was most likely meant to be, or None."""
    matches = difflib.get_close_matches(word.lower(), words, n=1, cutoff=CLOSENESS)
    if matches:
        return matches[0]
    return None


def did_you_mean(word, words, colon):
    """Return " Did you mean :submit?" for a typo, or "" if nothing is close."""
    found = closest(word, words)
    if found is None:
        return ""
    prefix = ":" if colon else ""
    return f" Did you mean {prefix}{found}?"
