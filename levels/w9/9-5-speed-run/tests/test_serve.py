"""9-5: checks that serve() leaves its input alone."""
import unittest

import main


class ServeTest(unittest.TestCase):
    """What the printed names cannot show."""

    def test_jobs_unchanged(self):
        """serve(jobs) does not change the list it is given."""
        jobs = [(3, "paint"), (1, "weld"), (2, "scan")]
        self.assertEqual(main.serve(jobs), ["weld", "scan", "paint"])
        self.assertEqual(jobs, [(3, "paint"), (1, "weld"), (2, "scan")])
