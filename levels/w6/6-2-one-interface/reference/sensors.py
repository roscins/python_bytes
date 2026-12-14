"""Sensors and the controller that reads them."""

from abc import ABC, abstractmethod
from typing import Protocol


class Reportable(Protocol):
    """Anything that can report."""

    def report(self) -> str:
        """Return the report."""


class Sensor(ABC):
    """A sensor with a name and a raw number."""

    def __init__(self, name: str, raw: int) -> None:
        """Store the values."""
        self.name = name
        self.raw = raw

    @abstractmethod
    def read(self) -> float:
        """Return the translated reading."""

    def report(self) -> str:
        """Return the name and reading."""
        return f"{self.name}: {self.read()}"


class HeatSensor(Sensor):
    """Counts in tenths of a degree."""

    def read(self) -> float:
        """Return degrees."""
        return self.raw / 10


class LightSensor(Sensor):
    """Counts in raw steps of light."""

    def read(self) -> float:
        """Return light steps."""
        return self.raw * 2


class BeaconTag:
    """A tag that only says it is there."""

    def __init__(self, name: str) -> None:
        """Store the values."""
        self.name = name

    def report(self) -> str:
        """Return the presence message."""
        return f"{self.name}: here"


def read_all(devices: list[Reportable]) -> list[str]:
    """Collect every device's report."""
    reports = []
    for device in devices:
        reports.append(device.report())
    return reports
