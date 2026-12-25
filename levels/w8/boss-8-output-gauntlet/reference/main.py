# 1. Read a file name and a limit.
# 2. Stream the file into readings.
# 3. Report the count, the alarms and the peak of each sensor.
"""Main program of the sensor stream."""

from stream.pipeline import over_limit, parse_stream


def report(name, limit):
    """Print the report for one sensor file."""
    with open(name) as file:
        readings = list(parse_stream(file))
    print(f"READINGS {len(readings)}")
    for reading in over_limit(readings, limit):
        print(f"ALARM {reading.sensor} {reading.tick} {reading.value}")
    peaks = {}
    for reading in readings:
        peaks[reading.sensor] = max(reading.value, peaks.get(reading.sensor, reading.value))
    for sensor in sorted(peaks):
        print(f"PEAK {sensor} {peaks[sensor]}")


if __name__ == "__main__":
    report(input(), int(input()))
