"""Read sensors.csv and print the report."""
import csv

from lab.report import build_report


def main():
    """Print the report for sensors.csv."""
    with open("sensors.csv", newline="") as source:
        reader = csv.reader(source)
        next(reader)
        for line in build_report(reader):
            print(line)


# Run only when this file is run, not when it is imported
if __name__ == "__main__":
    main()
