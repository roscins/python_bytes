"""The game must not crash when its output cannot write the stars."""

import io
import unittest

from engine.__main__ import make_output_safe


class OutputEncodingTest(unittest.TestCase):
    """Redirected output on Windows is often cp1252."""

    def test_cp1252_output_can_write_stars(self):
        """A cp1252 stream is switched to UTF-8."""
        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding="cp1252")
        make_output_safe([stream])
        stream.write("★☆ Ærø")
        stream.flush()
        self.assertEqual(raw.getvalue().decode("utf-8"), "★☆ Ærø")

    def test_capable_output_is_left_alone(self):
        """An encoding that has the stars is kept."""
        stream = io.TextIOWrapper(io.BytesIO(), encoding="utf-16")
        make_output_safe([stream])
        self.assertEqual(stream.encoding, "utf-16")
