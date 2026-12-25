"""Part of what the panel is checked against. Read-only."""

import unittest

import main
from panel.decorators import counted, logged, retry
from panel.instruments import make_counter, make_odometer


def add(a, b=0):
    """Add two numbers."""
    return a + b


class PanelTest(unittest.TestCase):
    """Checks closures and decorators directly."""

    def test_counters_are_independent(self):
        first = make_counter()
        second = make_counter()
        self.assertEqual([first(), first(), second()], [1, 2, 1])

    def test_odometer(self):
        trip = make_odometer(5)
        self.assertEqual(trip(), 5)
        self.assertEqual(trip(1, 2), 8)
        self.assertEqual(make_odometer()(4), 4)

    def test_counted(self):
        first = counted(add)
        second = counted(add)
        self.assertEqual(first.calls, 0)
        self.assertEqual(first(2, b=3), 5)
        self.assertEqual((first.calls, second.calls), (1, 0))
        self.assertEqual(first.__name__, "add")
        self.assertEqual(first.__doc__, "Add two numbers.")

    def test_logged(self):
        log = []
        wrapped = logged(log, "SUM")(add)
        self.assertEqual(log, [])
        self.assertEqual(wrapped(2, b=3), 5)
        self.assertEqual(log, ["SUM 5"])
        self.assertEqual(wrapped.__name__, "add")

    def test_retry(self):
        tries = []

        @retry(3)
        def jam(word, end="!"):
            """Always jams."""
            tries.append(word + end)
            raise ValueError("jam")

        with self.assertRaises(ValueError):
            jam("go", end="?")
        self.assertEqual(tries, ["go?", "go?", "go?"])
        self.assertEqual(jam.__name__, "jam")

    def test_retry_returns_result(self):
        self.assertEqual(retry(1)(add)(4, b=1), 5)


if __name__ == "__main__":
    unittest.main()
