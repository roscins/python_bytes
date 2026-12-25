# Plan: read the name, charge and commands
# Then: load the robot and run it
# Last: print the robot and the skip count
"""Start the robot."""
from robot.core import Robot


def main():
    """Read one mission, run it and print the result."""
    name = input()
    charge = int(input())
    robot = Robot(name, charge)
    for command in input().split():
        robot.queue.add(command)
    robot.run()
    print(robot)
    print(f"SKIPPED {robot.skipped}")


if __name__ == "__main__":
    main()
