"""The robot itself."""
from robot.parts import Battery, CommandQueue, Vector2D


class Robot:
    """A robot that follows queued commands."""

    def __init__(self, name, charge=100):
        """Build the robot at (0, 0)."""
        self.name = name
        self.position = Vector2D(0, 0)
        self.battery = Battery(charge)
        self.queue = CommandQueue()
        self.skipped = 0

    def run(self):
        """Carry out every queued command."""
        steps = {"N": Vector2D(0, 1), "E": Vector2D(1, 0),
                 "S": Vector2D(0, -1), "W": Vector2D(-1, 0)}
        while len(self.queue) > 0:
            command = self.queue.take()
            if command == "CHARGE":
                self.battery.charge = 100
            elif command in steps and self.battery.charge >= 10:
                self.position = self.position + steps[command]
                self.battery.charge -= 10
            else:
                self.skipped += 1

    def __str__(self):
        """Describe where the robot is."""
        return (f"{self.name} at ({self.position.x}, {self.position.y}), "
                f"charge {self.battery.charge}%")


def run_mission(commands, charge):
    """Run a new robot and return [x, y, charge, skipped]."""
    robot = Robot("Test", charge)
    for command in commands:
        robot.queue.add(command)
    robot.run()
    return [robot.position.x, robot.position.y,
            robot.battery.charge, robot.skipped]
