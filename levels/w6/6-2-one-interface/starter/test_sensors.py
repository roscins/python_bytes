"""Checks that the controller reads any mix of sensors."""

import contextlib
import io
import runpy
import typing
import unittest
from unittest import mock

import sensors


class SensorTests(unittest.TestCase):
    """The interface every device must follow."""

    def test_sensor_is_abstract(self):
        """A bare Sensor, or one without read(), cannot be built."""
        with self.assertRaises(TypeError):
            sensors.Sensor("bare", 1)

        class Silent(sensors.Sensor):
            """A sensor that forgot read()."""

        with self.assertRaises(TypeError):
            Silent("quiet", 1)

    def test_each_sensor_reads_its_own_way(self):
        """The two sensors translate their raw numbers."""
        for kind, raw, reading in [(sensors.HeatSensor, 300, 30.0),
                                   (sensors.LightSensor, 7, 14)]:
            self.assertTrue(issubclass(kind, sensors.Sensor))
            self.assertEqual(kind("a", raw).read(), reading)
            self.assertEqual(kind("a", raw).report(), f"a: {reading}")

    def test_report_is_shared(self):
        """report() works for a new kind of Sensor."""

        class Fixed(sensors.Sensor):
            """A new sensor."""

            def read(self):
                return 5

        self.assertEqual(Fixed("new", 0).report(), "new: 5")

    def test_beacon(self):
        """BeaconTag reports without being a Sensor."""
        self.assertFalse(issubclass(sensors.BeaconTag, sensors.Sensor))
        self.assertEqual(sensors.BeaconTag("bay").report(), "bay: here")

    def test_duck_typing(self):
        """read_all accepts anything with report()."""

        class Stranger:
            """Unrelated to every sensor."""

            def report(self):
                return "quack"

        devices = [Stranger(), sensors.BeaconTag("bay")]
        self.assertEqual(sensors.read_all(devices), ["quack", "bay: here"])

    def test_protocol_and_hints(self):
        """Reportable is a Protocol and the hints are there."""
        self.assertIn(typing.Protocol, sensors.Reportable.__bases__)
        hints = typing.get_type_hints(sensors.read_all)
        self.assertEqual(hints.get("devices"), list[sensors.Reportable])
        self.assertEqual(hints.get("return"), list[str])
        for method, result in [(sensors.Sensor.read, float),
                               (sensors.Sensor.report, str),
                               (sensors.BeaconTag.report, str),
                               (sensors.Reportable.report, str)]:
            self.assertEqual(typing.get_type_hints(method).get("return"),
                             result)

    def test_main_uses_read_all(self):
        """main.py prints what read_all returns."""
        output = io.StringIO()
        with mock.patch.object(sensors, "read_all", return_value=["ping"]):
            with contextlib.redirect_stdout(output):
                runpy.run_path("main.py", run_name="__main__")
        self.assertEqual(output.getvalue(), "ping\n")


if __name__ == "__main__":
    unittest.main()
