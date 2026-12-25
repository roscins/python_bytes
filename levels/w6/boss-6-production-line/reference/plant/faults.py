"""Line faults and the safe stop."""


class LineFault(Exception):
    """A fault on the production line."""


class JamFault(LineFault):
    """A part is stuck."""


class OverloadFault(LineFault):
    """A part is too heavy."""


class SafeStop:
    """Stop the belt when the block ends, however it ends."""

    def __init__(self, belt, log):
        """Remember the belt and the fault log."""
        self.belt = belt
        self.log = log

    def __enter__(self):
        """Hand out the belt."""
        return self.belt

    def __exit__(self, kind, error, trace):
        """Stop the belt and handle line faults only."""
        self.belt.speed = 0.0
        if isinstance(error, LineFault):
            self.log.append(str(error))
            return True
        return False
