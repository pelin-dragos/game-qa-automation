# game-qa-automation

Automated checks of a game build. The game, `Parcel Bot`, is a small original one made for this
project: the subject is the testing around it.

**Status:** stage 2 (the game).

```
uv run parcelbot                     # play
uv run pytest                        # rules, saving, command line, a winning replay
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

## Driving it without a window

```
uv run python scripts/route.py --seed 7 > win.txt
uv run parcelbot --headless --seed 7 --inputs win.txt --frames out
```

A replay holds one input per frame: `U D L R` move, `.` nothing, `E` confirm, `P` pause. The same
seed and replay give the same game. `--save` chooses the save file. The log goes to standard
output; an unexpected error is logged with the seed and frame and exits with code 70.

Notes: [stage 1](docs/stage-1-spike.md), [stage 2](docs/stage-2-game.md).
