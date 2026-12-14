"""Read every device through one interface."""

from sensors import BeaconTag, HeatSensor, LightSensor, read_all

# One list, three kinds of device
devices = [HeatSensor("core", 215), LightSensor("eye", 80), BeaconTag("dock")]
for line in read_all(devices):
    print(line)
