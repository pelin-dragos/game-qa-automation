# Stage 5: finding what nobody wrote a test for

2026-12-12.

## Built

- `scripts/bot.py`: makes inputs, planning on its own copy of the game.
- `scripts/defects.py`: names a failure (exception and function, without line numbers or values),
  shortens its inputs, writes the report.
- `scripts/explore.py`: the whole round against the packaged build. A short one (6 runs) is part
  of the tests.

## What the bot covers

100 runs, about 140,000 inputs, about 4 minutes on one laptop:

| | First version | Now |
|---|---|---|
| Level 1 and 2 floor visited | all | all |
| Level 3 floor visited | 37 of 74 | 73 of 74 |
| Victory screen reached | no | yes |

The first version walked into drones. It now keeps clear of them, and when a level holds nothing
new it collects the batteries and leaves.

**No defect was found in the game as it is.**

## Would it find one?

Three defects no written test looks for in this form, planted by hand, 40 runs each:

| Planted | Found as | Runs that hit it | Inputs to reproduce |
|---|---|---|---|
| Saving on level 2 crashes | `IndexError in game.py:_save` | 25 | 62 |
| Loading crashes once a battery was taken | `KeyError in game.py:_restore` | 21 | 17 |
| The game writes a save it then refuses | `load failed: ...` | 5 | 242 |

## Limits

- It only sees crashes, hangs, silent exits and refused saves. Wrong rules and wrong pictures are
  the work of the tests from stages 3 and 4.
- It plans with the source of the game. A defect that changes where one can walk changes its plan
  too.
- The shortened inputs are short, not the shortest possible.
- Hangs are reported without shortening, and no hang was planted to try it on a real build.
