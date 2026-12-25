"""The countdown of a wave that has a `timer`.

The time starts when the wave is first shown and is not saved. When it runs
out, the wave starts again: the starter code comes back and no score is lost.
"""

import time


class WaveTimer:
    """One running countdown.

    Attributes:
        key: (level id, wave number) of the wave it counts for.
        seconds: the whole time the wave gives.
        clock: a function that returns the time in seconds.
        started_at: the clock's time when the countdown started.
    """

    def __init__(self, key, seconds, clock=time.monotonic):
        """Start counting down now."""
        self.key = key
        self.seconds = seconds
        self.clock = clock
        self.started_at = clock()

    def time_left(self):
        """Return the seconds left (never below 0)."""
        return max(0, self.seconds - (self.clock() - self.started_at))

    def time_is_up(self):
        """Return True if the time has run out."""
        return self.time_left() <= 0
