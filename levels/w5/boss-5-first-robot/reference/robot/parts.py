"""The robot parts: Vector2D, Battery and CommandQueue."""
from collections import deque


class Vector2D:
    """A point or a step on the floor grid."""

    def __init__(self, x, y):
        """Store both coordinates."""
        self.x = x
        self.y = y

    def __add__(self, other):
        """Return the sum as a new Vector2D."""
        return Vector2D(self.x + other.x, self.y + other.y)

    def __eq__(self, other):
        """Compare both coordinates."""
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        """Equal positions share a hash."""
        return hash((self.x, self.y))

    def __str__(self):
        """Show the position to people."""
        return f"({self.x}, {self.y})"

    def __repr__(self):
        """Show the position as code."""
        return f"Vector2D({self.x}, {self.y})"


class Battery:
    """A battery with a charge from 0 to 100."""

    def __init__(self, charge=100):
        """Set the starting charge."""
        self.charge = charge

    @property
    def charge(self):
        """The charge in percent."""
        return self._charge

    @charge.setter
    def charge(self, value):
        """Refuse a charge outside 0-100."""
        if value < 0 or value > 100:
            raise ValueError("charge must be 0-100")
        self._charge = value


class CommandQueue:
    """Commands, served oldest first."""

    def __init__(self):
        """Start empty."""
        self.items = deque()

    def add(self, command):
        """Put a command at the back."""
        self.items.append(command)

    def take(self):
        """Remove and return the oldest command, or None."""
        if len(self.items) == 0:
            return None
        return self.items.popleft()

    def __len__(self):
        """Count the waiting commands."""
        return len(self.items)


def accepts_charge(value):
    """Return True if a Battery takes this charge."""
    battery = Battery()
    try:
        battery.charge = value
    except ValueError:
        return False
    return True


def vector_sum(pairs):
    """Return the repr of the sum of [x, y] pairs."""
    result = Vector2D(0, 0)
    for x, y in pairs:
        result = result + Vector2D(x, y)
    return repr(result)


def distinct_positions(pairs):
    """Return how many different positions the [x, y] pairs hold."""
    positions = set()
    for x, y in pairs:
        positions.add(Vector2D(x, y))
    return len(positions)


def serve(commands):
    """Return commands in the order a CommandQueue serves them."""
    queue = CommandQueue()
    for command in commands:
        queue.add(command)
    served = []
    while len(queue) > 0:
        served.append(queue.take())
    return served
