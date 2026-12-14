"""The belt motor and its PID controller."""

TUNED = (2.0, 4.0, 0.0)


class PID:
    """A PID controller."""

    def __init__(self, kp, ki, kd):
        """Store the gains."""
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0.0
        self.last_error = None

    def control(self, target, measured, dt):
        """Return the drive for one time step."""
        error = target - measured
        self.integral += error * dt
        slope = 0.0
        if self.last_error is not None:
            slope = (error - self.last_error) / dt
        self.last_error = error
        return self.kp * error + self.ki * self.integral + self.kd * slope


class Belt:
    """A motor-driven belt."""

    def __init__(self):
        """Start at rest with no load."""
        self.speed = 0.0
        self.load = 0.0

    def step(self, drive, dt):
        """Take one Euler step."""
        self.speed += (drive - self.load - self.speed) / 0.5 * dt


def simulate(kp, ki, kd, target, load, steps, dt):
    """Return the belt speed after each step, rounded to 3 decimals."""
    belt = Belt()
    belt.load = load
    pid = PID(kp, ki, kd)
    speeds = []
    for _ in range(steps):
        belt.step(pid.control(target, belt.speed, dt), dt)
        speeds.append(round(belt.speed, 3))
    return speeds


def pid_outputs(kp, ki, kd, target, readings, dt):
    """Return one controller's output for each reading, rounded to 3 decimals."""
    pid = PID(kp, ki, kd)
    outputs = []
    for measured in readings:
        outputs.append(round(pid.control(target, measured, dt), 3))
    return outputs
