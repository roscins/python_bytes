"""The workers: Worker, Welder, Gripper and Courier."""
from abc import ABC, abstractmethod

from plant.faults import JamFault, OverloadFault


class Worker(ABC):
    """Anything that works on parts."""

    def __init__(self, name):
        """Store the name and start counting."""
        self.name = name
        self.done = 0

    @abstractmethod
    def work(self, weight):
        """Work on one part and return a report."""


class Welder(Worker):
    """Welds parts of up to 50 kg."""

    def work(self, weight):
        """Weld the part."""
        if weight > 50:
            raise OverloadFault(f"{self.name} overload at {weight}")
        self.done += 1
        return f"{self.name} welds {weight}"


class Gripper:
    """A hand with a weight limit."""

    def __init__(self, limit):
        """Store the limit."""
        self.limit = limit

    def can_hold(self, weight):
        """Say whether the part fits."""
        return weight <= self.limit


class Courier(Worker):
    """Carries parts with a gripper."""

    def __init__(self, name, gripper):
        """Fit the gripper."""
        super().__init__(name)
        self.gripper = gripper

    def work(self, weight):
        """Carry the part."""
        if not self.gripper.can_hold(weight):
            raise JamFault(f"{self.name} cannot hold {weight}")
        self.done += 1
        return f"{self.name} carries {weight}"
