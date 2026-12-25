# D3: wave time limits

## Format
Optional `timer = <seconds>` (at least 10) in a `[[wave]]`. `time_limit` stays
what it was: how long the player's program may run.

## Choices made (recommended option, not waiting for approval)
1. When the time runs out the wave starts again with its starter code. No score, coins or lives are lost.
2. The countdown is not saved: opening the wave again starts it over.
3. A passed wave is not timed.
4. Boss levels keep their level `time_limit` and cannot set `timer`.
5. No existing level gets a timer in this step; exam mode uses its own clock.
6. In line mode the time is checked at submit.
