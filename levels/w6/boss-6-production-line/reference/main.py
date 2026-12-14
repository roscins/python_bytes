# Plan: read the belt target and the items
# Then: feed every item to the line and print its report
# Last: print the totals
"""Start the production line."""
from plant.line import Line, default_workers


def main():
    """Run one shift."""
    target = float(input())
    line = Line(target, default_workers())
    for item in input().split():
        for report in line.handle(item):
            print(report)
    print(f"PARTS {line.parts} FAULTS {len(line.log)}")


if __name__ == "__main__":
    main()
