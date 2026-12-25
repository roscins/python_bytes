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


# Start the report
main()
