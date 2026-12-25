# Design note: every screen fits 80 x 24

Choices made (the recommended option of each):

- **Plain mode, tall screens:** split into pages of 22 lines with the usual
  "Enter to continue" pause (rejected: leave them to scroll). A command typed
  at the pause is still handled; only an empty line or "s" is used up.
- **Predict waves with long code:** the code scrolls with Up and Down, and the
  answer stays on screen (rejected: PgUp/PgDn, which already turns the panel).
- **Long project file lists:** wrapped onto a second row, taken from the editor.
- **Exam:** a typed answer shows its last 3 lines instead of 4.

`tests/test_screen_fit.py` checks every level, wave, menu and exam question.
