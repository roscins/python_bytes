# D5: exam mode

A title-menu entry: timed "what does this print?" and multiple-choice questions. No code is run.

## Choices made (recommended option, not waiting for approval)
1. Questions come from the predict and choice waves already in the levels, plus the bank in `levels/exam.toml`: two predict, two trace and two explain questions for each course week (34-45; week 40 has no teaching).
2. "Finished worlds" means every level of the world is cleared; before that, the cleared levels. The menu entry appears once there is a question.
3. 10 random questions, 10 minutes for the whole exam. An answer after the time is up counts as wrong.
4. An output is typed line by line and ends with an empty line.
5. The result is shown per world (the topic). Nothing is saved and no score, coin or star changes.
6. Review ("explain") waves are left out: their marking needs the full screen picker.
7. Questions longer than 17 lines are left out, to fit the screen.
