# Stage 3: driving the build

2026-12-12.

## Built

- `--record` writes the inputs of a played game; `--level` starts on a level.
- `scripts/driver.py` runs a build from outside: replay and save files in, log and frames out.
- `tests/packaged/`: a smoke test, one replay per level and one for the whole game, saving in one
  run and continuing in the next, a broken save.

## Why the replays are files in Git

A route searched during the test run would adapt to a defect: with walls that are not solid it
would simply walk through them. A recorded replay keeps expecting the old behaviour.

## Can these tests fail?

Four defects put into the game one at a time, by hand (the full catalogue is stage 6):

| Defect | Build tests that failed |
|---|---|
| Walls are not solid | 3 |
| Loading forgets when the drones move next | 2 |
| Loading brings every battery back | 1 |
| Pausing crashes | 4 |

The second one first failed only one test: the save test compared the final screen of a won game,
which does not show the drones. It now compares a frame from the middle of the game.

## Checks

52 tests on Windows and in the Linux container, the packaged build included.

## Not checked

Recording from a real keyboard session (tested with fed key events), and a replay recorded on one
system played on another by hand (the same files pass on both).
