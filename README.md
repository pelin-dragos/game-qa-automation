# game-qa-automation

[![CI](https://github.com/pelin-dragos/game-qa-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/pelin-dragos/game-qa-automation/actions/workflows/ci.yml)

Automated checks of a game build. The game, `Parcel Bot`, is a small original one made for this
project: the subject is the testing around it.

**Status:** stage 6 (planted defects).

```
uv run parcelbot                     # play
uv run pytest                        # everything, the packaged build included (about 1 min)
uv run pytest -m "not build"         # without packaging the game
uv run python scripts/spike.py       # same frames on Windows, Linux and in a build?
```

## The game

Collect every battery, then reach the exit. Drones patrol; touching one costs a life and restarts
the level. Three levels, three lives.

| Key | Does |
|---|---|
| Arrows | move; choose in a menu |
| Enter | confirm |
| P or Esc | pause, resume |

Save from the pause menu; `CONTINUE` in the main menu loads it.

## Testing a build

`uv run pytest tests/packaged` packages the game with PyInstaller and checks the result from
outside: it starts and quits, the recorded replays in `replays/` still finish each level, and a
save continues as if the game had never stopped. Set `PARCELBOT_BUILD` to an executable to test
that one instead. After an intended change to a level or a rule:
`uv run python scripts/record_replays.py`, and read the diff.

To report a defect found by playing: `uv run parcelbot --record session.txt`, then attach the
file and the seed. It replays with `--headless --seed N --inputs session.txt`. A session that used
`CONTINUE` also needs the save file it started from.

## Looking at the screen

- **Approved pictures:** ten screens in `baselines/screens` must match pixel for pixel.
- **Rules on every frame of a whole game:** the top bar is read with OpenCV and must agree with
  what is on the floor; the robot and drones are there and on the grid; the exit looks open only
  when every battery is in.

A failed picture leaves `reports/diff/<name>.png`: expected, actual and the changed pixels marked.
After an intended change to the looks:

```
docker compose run --rm --build approve           # what changed?
docker compose run --rm approve --write           # after looking at it
```

## Exploring

```
uv run python scripts/explore.py --runs 100      # about 4 minutes
```

A bot plays the packaged build with made-up inputs, heading for places it has not been and keeping
clear of drones. A crash, a hang, a silent exit or a save the game wrote and then refuses is a
defect. Runs that fail the same way become one defect, its inputs are shortened, and
`reports/defects/index.html` shows the command that reproduces it, the screen just before, and the
log. A crash is something it can see; a wrong score or a wrong picture is not.

## Can the tests fail?

```
uv run python scripts/prove_defects.py
```

21 [planted defects](docs/planted-defects.md), one at a time, each with the tests named for it in
advance. All 21 are caught. It needs the game's source files to be committed, and it puts them
back after each one.

## Driving it without a window

```
uv run python scripts/route.py --seed 7 > win.txt
uv run parcelbot --headless --seed 7 --inputs win.txt --frames out
```

A replay holds one input per frame: `U D L R` move, `.` nothing, `E` confirm, `P` pause. The same
seed and replay give the same game. `--save` chooses the save file, `--level 2` starts on a level. The log goes to standard
output; an unexpected error is logged with the seed and frame and exits with code 70.

Notes: [stage 1](docs/stage-1-spike.md), [stage 2](docs/stage-2-game.md),
[stage 3](docs/stage-3-driving.md),
[stage 4](docs/stage-4-screen.md),
[stage 5](docs/stage-5-exploring.md),
[stage 6](docs/stage-6-defects.md).
