"""Grade a short written note against a keyword rubric.

A rubric is a list of points, each {"point": what a good note says, "words":
words that show it was said}. The words match from the start of a word, so
"test" also finds "testing". This cannot judge whether the note is right: the
player compares it with the model answer afterwards.
"""

import re

from grader.checks import CheckResult


def mentions(text, words):
    """Return True if one of `words` starts a word of `text`."""
    return any(re.search(rf"\b{re.escape(word)}", text, re.IGNORECASE) for word in words)


def grade_note(wave, text):
    """Return the checks of a written wave: long enough, and enough rubric points."""
    words = len(text.split())
    long_enough = CheckResult(words >= wave.min_words, f"is at least {wave.min_words} words",
                              f"Your note has {words} words.")
    missed = [item["point"] for item in wave.rubric if not mentions(text, item["words"])]
    made = len(wave.rubric) - len(missed)
    covers = CheckResult(made >= wave.need,
                         f"covers {wave.need} of {len(wave.rubric)} points",
                         f"It covers {made}. Think about: " + "; ".join(missed))
    return [long_enough, covers]
