"""Check that the catalogue is a dictionary, however it was made."""

import unittest

import main


class Catalogue(unittest.TestCase):
    """The task asks for a dict."""

    def test_is_a_dict(self):
        """catalogue is a dict."""
        found = getattr(main, "catalogue", None)
        self.assertIsInstance(found, dict, "build the totals in a dict named catalogue")


if __name__ == "__main__":
    unittest.main()
