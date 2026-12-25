"""Plain mode shows an exam question once, however many lines the answer has."""

import unittest

from engine.__main__ import hold_exam
from engine.exam import Question


class PlainExamTest(unittest.TestCase):
    """A screen reader must not hear the question again after every line."""

    def test_question_is_written_once(self):
        """Two answer lines, one copy of the question, and the answer counts."""
        written = []
        typed = iter(["1", "2", "", ""])
        hold_exam([Question(1, "What is printed?", "1\n2", True)],
                  lambda prompt: next(typed), written.append)
        self.assertEqual(sum("What is printed?" in text for text in written), 1)
        self.assertIn("Total 1/1", written[-1])

    def test_the_result_starts_on_a_new_line_after_ctrl_d(self):
        """Ctrl-D leaves the cursor on the prompt, so an empty line is written first."""
        written = []

        def end_of_input(prompt):
            """Press Ctrl-D."""
            raise EOFError

        hold_exam([Question(1, "What is printed?", "1", True)], end_of_input, written.append)
        result = next(number for number, text in enumerate(written) if "EXAM RESULT" in text)
        self.assertEqual(written[result - 1], "")
