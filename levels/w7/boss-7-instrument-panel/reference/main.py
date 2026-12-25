# Read the robot's name, charge and commands.
# Run the mission with a fresh robot.
# Print where it is, then the log and the count.
"""Main program of the instrument panel."""

from panel.core import run_mission


def main():
    """Run one mission from input."""
    name = input()
    charge = int(input())
    commands = input().split()
    x, y, left, count, log = run_mission(commands, charge)
    print(f"{name} at ({x}, {y}), charge {left}%")
    for entry in log:
        print(entry)
    print(f"COMMANDS {count}")


if __name__ == "__main__":
    main()
