# game-qa-automation

Automated checks of a game build. The game, `Parcel Bot`, is a small original one made for this
project: the subject is the testing around it.

**Status:** stage 1 (foundation and spike). Nothing below is a finished game yet.

```
uv run parcelbot                                              # play (arrow keys, Esc quits)
uv run parcelbot --headless --seed 7 --inputs replay.txt --frames out   # no window
uv run pytest
uv run python scripts/spike.py                                # frames: Windows, Linux, build
```

A replay file holds one letter per frame: `U`, `D`, `L`, `R`, or `.` for no input.

Findings of the spike: [docs/stage-1-spike.md](docs/stage-1-spike.md).
