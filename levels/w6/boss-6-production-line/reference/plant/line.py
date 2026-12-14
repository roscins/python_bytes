"""The production line that joins the parts."""
from plant.belt import PID, TUNED, Belt
from plant.faults import JamFault, OverloadFault, SafeStop
from plant.modes import Mode, next_mode
from plant.robots import Courier, Gripper, Welder


class Line:
    """A belt, some workers and a mode."""

    def __init__(self, target, workers):
        """Start IDLE with an empty fault log."""
        self.target = target
        self.workers = workers
        self.belt = Belt()
        self.mode = Mode.IDLE
        self.log = []
        self.parts = 0

    def handle(self, item):
        """Handle one event or part weight and return the report lines."""
        if not item.isdigit():
            self.mode = next_mode(self.mode, item)
            return [f"MODE {self.mode.name}"]
        if self.mode != Mode.RUNNING:
            return [f"SKIP {item}"]
        return self.make(int(item))

    def make(self, weight):
        """Run the belt and let every worker handle the part."""
        lines = []
        faults = len(self.log)
        with SafeStop(self.belt, self.log) as belt:
            belt.load = weight / 10
            pid = PID(TUNED[0], TUNED[1], TUNED[2])
            for _ in range(200):
                belt.step(pid.control(self.target - belt.speed, 0.05), 0.05)
            lines.append(f"BELT {belt.speed:.0f}")
            for worker in self.workers:
                lines.append(worker.work(weight))
        if len(self.log) > faults:
            self.mode = next_mode(self.mode, "fail")
            lines.append(f"FAULT: {self.log[-1]}")
        else:
            self.parts += 1
        return lines


def try_stop(kind):
    """Run a safe stop over a moving belt and return [speed, log]."""
    belt = Belt()
    belt.speed = 5.0
    log = []
    with SafeStop(belt, log):
        if kind == "jam":
            raise JamFault("jam")
        if kind == "overload":
            raise OverloadFault("overload")
    return [belt.speed, log]


def default_workers():
    """Return the welder Arc and the courier Bolt."""
    return [Welder("Arc"), Courier("Bolt", Gripper(30))]
