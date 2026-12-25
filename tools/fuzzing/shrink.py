"""Cut a failing list of steps down (delta debugging)."""

import time


def shrink(steps, still_fails, budget=60.0, clock=time.monotonic):
    """Return a shorter list of steps for which `still_fails` is still True.

    Pieces are removed, halves first and then smaller ones, until no single
    step can go or the time budget is used up.
    """
    deadline = clock() + budget
    size = max(1, len(steps) // 2)
    while steps and clock() < deadline:
        removed = False
        start = 0
        while start < len(steps) and clock() < deadline:
            shorter = steps[:start] + steps[start + size:]
            if still_fails(shorter):
                steps = shorter
                removed = True
            else:
                start = start + size
        if size == 1 and not removed:
            break
        size = max(1, size // 2)
    return steps
