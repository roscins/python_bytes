"""6-3: the fault family and the belt."""
import unittest


class FamilyTest(unittest.TestCase):
    """What the brief says about the faults."""

    def test_motor_fault_is_a_conveyor_fault(self):
        """MotorFault belongs to the ConveyorFault family."""
        import main

        self.assertTrue(issubclass(main.MotorFault, main.ConveyorFault))

    def test_belt_passes_faults_on(self):
        """Belt stops but does not swallow a fault."""
        import main

        with self.assertRaises(KeyError):
            with main.Belt():
                raise KeyError("x")
