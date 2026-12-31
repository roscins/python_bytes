"""Check that the catalogue is a dictionary, however it was made."""

import contextlib
import io
import runpy
import unittest
from unittest import mock

import main


class Catalogue(unittest.TestCase):
    """The task asks for a dict."""

    def test_is_a_dict(self):
        """catalogue is a dict."""
        found = getattr(main, "catalogue", None)
        self.assertIsInstance(found, dict, "build the totals in a dict named catalogue")


    def test_times_the_searches(self):
        """The three searches are timed with time.perf_counter()."""
        with mock.patch("time.perf_counter", return_value=0.0) as clock:
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(main.__file__)
        self.assertGreaterEqual(clock.call_count, 4,
                                "time each search with time.perf_counter() before and after")

if __name__ == "__main__":
    unittest.main()
