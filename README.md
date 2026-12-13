# game-qa-automation

[![CI](https://github.com/pelin-dragos/game-qa-automation/actions/workflows/ci.yml/badge.svg)](https://github.com/pelin-dragos/game-qa-automation/actions/workflows/ci.yml)

Automated testing of a game build: does it start, can the levels still be finished, does it crash,
does it look as it should. The game, **Parcel Bot**, is a small original one made for this project.

![The packaged game playing a recorded replay of all three levels](docs/demo.gif)

[Test report](https://pelin-dragos.github.io/game-qa-automation/) ·
[Latest exploration](https://pelin-dragos.github.io/game-qa-automation/exploration/) ·
[What a defect report looks like](https://pelin-dragos.github.io/game-qa-automation/example-defect/)
(a defect planted on purpose)

## Try it

Needs [uv](https://docs.astral.sh/uv/); Docker only for the container commands.

```
git clone https://github.com/pelin-dragos/game-qa-automation
cd game-qa-automation
uv run pytest                        # packages the game and tests it, about 1 minute
uv run parcelbot                     # play it
docker compose run --rm checks       # the same tests in a Linux container
```

## How it is tested

The build takes a seed and a file with one input per frame, so every run can be repeated and needs
no screen or keyboard.

| Check | What it does |
|---|---|
| Smoke | the build starts, plays, pauses and quits cleanly |
| Replays | recorded inputs still finish each level and the whole game |
| Save and load | saved in one run, continued in the next, ends the same; a broken save is refused |
| Approved pictures | ten screens match pixel for pixel; a failure shows expected, actual and the difference |
| Frame rules | on every frame of a game, OpenCV reads the top bar and compares it with what is on the floor |
| Exploration | a bot plays with made-up inputs; crashes are grouped, shortened and reported |
| [Planted defects](docs/planted-defects.md) | 21 defects, each must make its named tests fail: all do |

More in [the test strategy](docs/test-strategy.md), [the metrics](docs/metrics.md) and
[the decisions](docs/adr/).

## What it does not check, and why

- **Whether the game is good:** speed, difficulty and feel need a person.
- **Real keyboards and timing:** inputs are fed frame by frame.
- **Sound, frame rate under load, screen scaling, macOS.**
- **Wrong rules, during exploration:** the bot sees crashes, hangs and refused saves only.
- It is a small 2D game with no engine such as Unity or Unreal.

## Commands

```
uv run python scripts/explore.py --runs 100          # explore; reports/defects/index.html
uv run python scripts/prove_defects.py               # plant each defect and check it is caught
uv run python scripts/record_replays.py              # after a level or rule changes on purpose
docker compose run --rm --build approve              # what looks different? add --write to accept
uv run parcelbot --record session.txt                # record your own play, to report a defect
uv run parcelbot --headless --seed 1 --inputs replays/whole-game.txt --frames out
```

Game keys: arrows move and choose, Enter confirms, P or Esc pauses. Collect every battery, then
reach the exit; touching a drone costs one of three lives. A headless replay uses `U D L R`, `.`,
`E` and `P`; a crash is logged with seed and frame and exits with code 70.

## Layout

| Path | Holds |
|---|---|
| `src/parcelbot/` | the game |
| `scripts/` | driving the build, the eyes, the bot, the reports |
| `tests/`, `planted/` | the tests and the planted defects |
| `replays/`, `baselines/` | recorded inputs and approved pictures |
| `docs/` | strategy, decisions, metrics, notes of each stage |

MIT licence. See [CONTRIBUTING](CONTRIBUTING.md).
