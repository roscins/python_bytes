"""Run the assembly line crew."""
from robots import DeliveryRobot, WeldingRobot

welder = WeldingRobot("Ada", 80, 300)
courier = DeliveryRobot("Bo", 60)
courier.gripper.hold("bolts")
print(welder.report())
print(courier.report())
