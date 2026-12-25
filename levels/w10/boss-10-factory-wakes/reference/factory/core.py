"""The waking factory: state machine, control, planning and scheduling."""
from collections import deque

NEXT_STATE = {("OFF", "start"): "RUNNING", ("RUNNING", "fault"): "FAULT",
              ("RUNNING", "stop"): "OFF", ("FAULT", "reset"): "OFF"}


def run_states(events):
    """Return the state after each event, starting from OFF."""
    state = "OFF"
    states = []
    for event in events:
        state = NEXT_STATE.get((state, event), state)
        states.append(state)
    return states


def control(speed, target, gain, steps):
    """Move the speed towards the target and return it, rounded to 2 decimals."""
    for _ in range(steps):
        speed = speed + gain * (target - speed)
    return round(speed, 2)


def neighbours(grid, cell):
    """Return the open cells next to a cell."""
    row, column = cell
    for r, c in ((row + 1, column), (row - 1, column), (row, column + 1), (row, column - 1)):
        if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != "#":
            yield r, c


def shortest_path(grid):
    """Return the number of steps from S to G, or -1."""
    start = next((r, c) for r, line in enumerate(grid)
                 for c, cell in enumerate(line) if cell == "S")
    steps = {start: 0}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        if grid[cell[0]][cell[1]] == "G":
            return steps[cell]
        for other in neighbours(grid, cell):
            if other not in steps:
                steps[other] = steps[cell] + 1
                queue.append(other)
    return -1


def best_value(jobs, capacity):
    """Return the most value of [hours, value] jobs that fit."""
    table = [0] * (capacity + 1)
    for hours, value in jobs:
        for room in range(capacity, hours - 1, -1):
            table[room] = max(table[room], table[room - hours] + value)
    return table[capacity]
