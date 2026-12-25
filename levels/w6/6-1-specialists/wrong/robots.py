"""The assembly line crew."""


class Robot:
    """The shared chassis."""

    def __init__(self, name, battery):
        """Store what every robot has."""
        self.name = name
        self.battery = battery

    def report(self):
        """Describe the robot."""
        return f"{self.name}: {self.battery}%"


class Gripper:
    """A part that holds one item."""

    def __init__(self):
        """Start empty."""
        self.item = None

    def hold(self, item):
        """Pick up an item."""
        self.item = item


# A welder is a Robot, so it inherits.
class WeldingRobot(Robot):
    """A robot that welds."""

    def __init__(self, name, battery, heat):
        """Add the heat setting."""
        super().__init__(name, battery)
        self.heat = heat

    def report(self):
        """Add the heat to the report."""
        return f"{super().report()} weld {self.heat}"


# A courier is a Robot, but it only has a Gripper.
class DeliveryRobot(Robot):
    """A robot that carries things."""

    def __init__(self, name, battery):
        """Fit a gripper."""
        super().__init__(name, battery)
        self.gripper = Gripper()

    def report(self):
        """Add the load to the report."""
        return f"{super().report()} carrying {self.gripper.item}"


class Tracked:
    """A tracking tag that can be mixed into a robot."""

    def report(self):
        """Mark the report."""
        return super().report() + " [tracked]"


class TrackedCourier(DeliveryRobot, Tracked):
    """A courier with a tracking tag."""


def count_welders(robots):
    """Return how many of the robots are welders."""
    count = 0
    for robot in robots:
        if isinstance(robot, WeldingRobot):
            count += 1
    return count
