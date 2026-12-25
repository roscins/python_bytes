# Plan: read the readings
# Then: turn them into numbers
# Last: print the summary
"""Start the controller."""
from legacy.controller import summary


def main():
    """Read one line and print the summary."""
    readings = [int(part) for part in input().split()]
    print(summary(readings))


if __name__ == "__main__":
    main()
