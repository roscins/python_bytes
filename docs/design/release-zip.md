# Release zip and CI

## Question
What goes in the release zip, and how is it tested?

## Options
1. Zip the whole repository. Simple, but ships tests, tools and design notes.
2. Zip an allow-list: the game's folders, play.py, README, LICENSE and the
   player handbook. **Chosen.**
3. Build a zipapp (.pyz). The game reads levels and art as files, so it would
   need changes in the engine.

## Testing
tools/smoke_release.py unpacks the zip into a temporary folder and starts the
game with --plain and --accessible. CI runs it on Linux, macOS and Windows.
It does not test the full-screen mode, which needs a real terminal.
