# Stage 4: looking at the screen

2026-12-12.

## Built

- `scripts/vision.py`: finds sprites (OpenCV template matching), reads the top bar, compares two
  pictures and draws where they differ.
- Approved pictures: ten screens, five sprites, the letters of the top bar. Made in the Linux
  container by `approve_screens.py`, which only reports unless told to write.
- Two kinds of test on the packaged build: **exact pictures** for still screens, and **rules on
  every frame** of the winning replay, which need no picture per frame.

## Can these tests fail?

Five changes to the drawing, one at a time, by hand:

| Change | Screens that failed (of 10) | Frame rules |
|---|---|---|
| Top bar pushed off the right edge | 6 | failed |
| Exit always looks open | 4 | the exit rule failed |
| Robot drawn 3 pixels off its cell | 4 | the robot rule failed |
| Battery counter one too high | 6 | failed |
| Battery colour slightly darker | 5 | the battery rule failed |

"Failed" without a name: the top bar could not be read, which stops every frame rule at once.

## What the tests found while being written

- The first robot sprite was cut from a cell that is a wall, so the robot was never recognised.
- Level 3 has four drones, not the three the test assumed.
- Two drones can cross on one cell and look like one; the rule allows that for one drone step.

The first two were mistakes in the tests, not in the game.

## Checks

70 tests on Windows and in the Linux container. The pictures approved in the container also match
on Windows.

## Limits

- The rules run on one replay, seed 1.
- An exact comparison fails on any intended change of looks: that is what `--write` is for.
- The letters and sprites are cut by the game's own drawing code. They are trusted because a
  person looked at them when approving.
