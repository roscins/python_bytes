# D4: legacy-code missions

## Choices made (recommended option, not waiting for approval)
1. `exempt` is a list of project paths in a wave, not a flag in each file.
2. Read-only already means the player cannot change a file, so D4 adds only the exemption.
3. Read-only modules that are not exempt are now checked too; before, only editable files were.
4. An exempt file may also be editable, for refactoring missions.
