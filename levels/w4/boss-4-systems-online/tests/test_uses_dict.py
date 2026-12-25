"""Check that the program makes a dictionary: {}, dict() or a comprehension."""

import ast
import unittest

import main


class UsesDict(unittest.TestCase):
    """The task asks for a dict."""

    def test_makes_a_dict(self):
        """build_report() makes a dict."""
        with open(main.__file__, encoding="utf-8") as source:
            tree = ast.parse(source.read())
        made = any(
            isinstance(node, (ast.Dict, ast.DictComp))
            or (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "dict")
            for node in ast.walk(tree))
        self.assertTrue(made, "count the warnings in a dict")


if __name__ == "__main__":
    unittest.main()
