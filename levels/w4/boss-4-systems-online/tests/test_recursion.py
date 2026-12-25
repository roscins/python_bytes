"""Check that the named function really calls itself."""

import sys
import unittest

import main


def calls_itself(function, *arguments):
    """Return True if some function is entered again while it is still running."""
    found = []

    def watch(frame, event, _):
        """Look for the code of a new call further down the stack."""
        caller = frame.f_back
        ours = frame.f_code.co_filename == main.__file__
        while event == "call" and ours and caller is not None:
            if caller.f_code is frame.f_code:
                found.append(True)
            caller = caller.f_back

    sys.setprofile(watch)
    try:
        function(*arguments)
    finally:
        sys.setprofile(None)
    return bool(found)


class Recursion(unittest.TestCase):
    """The task asks for recursion."""

    def test_recursion(self):
        """total() calls itself on a smaller input."""
        self.assertTrue(calls_itself(main.total, [1, 2, 3]), "total() must call itself")


if __name__ == "__main__":
    unittest.main()
