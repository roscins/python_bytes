# Plan: read the floor and the hours
# Then: plan the route and the shift
# Last: print the report
"""Wake the factory."""
from factory.core import best_value, shortest_path

JOBS = [[3, 4], [4, 5], [2, 3]]


def main():
    """Read one floor and the hours, then report."""
    floor = input().split("/")
    hours = int(input())
    print(f"STEPS {shortest_path(floor)}")
    print(f"VALUE {best_value(JOBS, hours)}")


if __name__ == "__main__":
    main()
