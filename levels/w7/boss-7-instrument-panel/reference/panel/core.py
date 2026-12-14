"""The robot, built from closures and watched by decorators."""

from functools import lru_cache, reduce

from panel.decorators import counted, logged

STEPS = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


def make_robot(charge=100):
    """Return the two functions of a new robot: execute and status."""
    x = 0
    y = 0

    def execute(command):
        """Carry out one command and say how it went."""
        nonlocal x, y, charge
        if command == "CHARGE":
            charge = 100
        elif command in STEPS and charge >= 10:
            step_x, step_y = STEPS[command]
            x += step_x
            y += step_y
            charge -= 10
        else:
            return f"{command} skipped"
        return f"{command} ok"

    def status():
        """Return x, y and charge."""
        return [x, y, charge]

    return execute, status


def run_mission(commands, charge=100):
    """Run a new robot: return [x, y, charge, command count, log]."""
    log = []
    execute, status = make_robot(charge)
    execute = counted(logged(log, "LOG")(execute))
    for command in commands:
        execute(command)
    return status() + [execute.calls, log]


def ok_summary(log):
    """Join the entries that ended ok."""
    good = filter(lambda entry: entry[-3:] == " ok", log)
    return reduce(lambda text, entry: f"{text}, {entry}" if text else entry,
                  good, "")


@lru_cache
def route_count(east, north):
    """Count the shortest routes to a point east and north."""
    if east == 0 or north == 0:
        return 1
    return route_count(east - 1, north) + route_count(east, north - 1)
