"""6-4: the table and the State pattern."""
import unittest


class DesignTest(unittest.TestCase):
    """What the brief promises about the two designs."""

    def test_table_is_a_dict(self):
        """TABLE is a dict that holds the moves."""
        import main

        self.assertIsInstance(main.TABLE, dict)
        # A flat {(mode, event): mode} table or a nested {mode: {event: mode}} one.
        moves = 0
        for value in main.TABLE.values():
            moves += len(value) if isinstance(value, dict) else 1
        self.assertGreaterEqual(moves, 6)

    def test_states_return_state_objects(self):
        """handle() returns the next state object."""
        import main

        moves = [(main.Idle, "start", main.Running), (main.Idle, "fail", main.Fault),
                 (main.Running, "pause", main.Paused), (main.Running, "stop", main.Idle),
                 (main.Running, "fail", main.Fault), (main.Paused, "resume", main.Running),
                 (main.Paused, "stop", main.Idle), (main.Paused, "fail", main.Fault),
                 (main.Fault, "reset", main.Idle), (main.Idle, "pause", main.Idle),
                 (main.Running, "reset", main.Running), (main.Paused, "start", main.Paused),
                 (main.Fault, "stop", main.Fault)]
        for state, event, after in moves:
            self.assertIsInstance(state().handle(event), after)
