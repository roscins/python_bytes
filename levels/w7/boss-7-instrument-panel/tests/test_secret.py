"""Boss 7: tests the player does not see."""
import functools
import importlib
import unittest
from unittest import mock


class SecretTest(unittest.TestCase):
    """What the brief promises beyond the visible tests."""

    def test_counters_are_separate(self):
        """Two counters count on their own."""
        from panel.instruments import make_counter

        first, second = make_counter(), make_counter()
        self.assertEqual((first(), first(), second()), (1, 2, 1))

    def test_names_are_kept(self):
        """A decorated function keeps its name and docstring."""
        from panel.decorators import counted, logged, retry

        def probe():
            """Look."""
            return 1

        for decorator in (counted, logged([], "X"), retry(2)):
            wrapped = decorator(probe)
            self.assertEqual((wrapped.__name__, wrapped.__doc__), ("probe", "Look."))

    def test_large_routes_are_fast(self):
        """route_count answers for a large grid."""
        from panel.core import route_count

        self.assertEqual(route_count(30, 30), 118264581564861424)


    def test_summary_uses_filter_and_reduce(self):
        """ok_summary works with filter and functools.reduce."""
        import panel.core

        with mock.patch("functools.reduce", wraps=functools.reduce) as reduce_calls:
            with mock.patch("builtins.filter", wraps=filter) as filter_calls:
                core = importlib.reload(panel.core)
                core.ok_summary(["LOG N ok", "LOG E skipped"])
        self.assertTrue(filter_calls.called, "ok_summary must use filter")
        self.assertTrue(reduce_calls.called, "ok_summary must use functools.reduce")
