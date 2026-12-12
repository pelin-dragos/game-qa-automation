# Stage 2: the game

2026-12-12.

## Built

Three levels, main menu, pause, save and load, three lives, patrolling drones, a log of what
happens. The rules (`game.py`) have no drawing and no clock: one input is one frame.

## Choices

- **The seed** only decides which way each drone sets off.
- **A save is not trusted:** version, types and ranges are checked, and a state that does not fit
  the level is refused with `SAVE IS BROKEN`. It is written to a temporary file first.
- **Every level is shown to be winnable:** `scripts/route.py` searches the game itself for inputs
  that finish each level without being caught, and a test replays the whole game through the
  command line.

## Checks

43 tests on Windows and in the Linux container. The frames of a 600-input run are identical on
both systems, from source and from a packaged build.

## Not checked

- **Playing by hand:** whether the game feels right, whether key repeat and drone speed are
  comfortable. The window loop is tested with fed key events, not with a keyboard.
- The packaged build was only run through the spike's replay, not through menu, save and load.
  That is stage 3.
