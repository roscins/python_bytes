"""The operating modes of the line."""
from enum import Enum


class Mode(Enum):
    """The four modes."""

    IDLE = 1
    RUNNING = 2
    PAUSED = 3
    FAULT = 4


TRANSITIONS = {
    (Mode.IDLE, "start"): Mode.RUNNING,
    (Mode.RUNNING, "pause"): Mode.PAUSED,
    (Mode.RUNNING, "stop"): Mode.IDLE,
    (Mode.PAUSED, "resume"): Mode.RUNNING,
    (Mode.PAUSED, "stop"): Mode.IDLE,
    (Mode.FAULT, "reset"): Mode.IDLE,
}


def next_mode(mode, event):
    """Return the mode after an event."""
    if event == "fail":
        return Mode.FAULT
    return TRANSITIONS.get((mode, event), mode)


def run_events(events):
    """Return the mode name after each event, starting IDLE."""
    mode = Mode.IDLE
    names = []
    for event in events:
        mode = next_mode(mode, event)
        names.append(mode.name)
    return names
