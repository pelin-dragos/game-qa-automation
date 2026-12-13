# Test strategy

## Under test

`Parcel Bot`, as a packaged build. The questions for every new build: does it start, can the levels
still be finished, does it crash, does it look as it should.

## Risks, by how much they would hurt a player

| Risk | Level | Covered by | Planted defects |
|---|---|---|---|
| The build does not start or crashes | High | smoke test, exploration bot | D10, D15 |
| A level cannot be finished | High | recorded replays | D02 |
| A save is lost or comes back different | High | save in one run, continue in the next | D11–D14 |
| A rule is broken (walls, drones, lives, exit) | High | rule unit tests, replays | D01, D03–D08 |
| Something is drawn wrong or not at all | Medium | approved pictures, rules on every frame | D16–D21 |
| A menu does not do what it says | Medium | smoke test, screens | D09 |

## Levels

- **Smoke:** start, play one step, pause, quit. Seconds.
- **Unit:** rules, saving, the eyes of the screen checks, the bot and the report tools.
- **Build:** replays, saves, screens and frame rules against the packaged game.
- **Exploration:** 6 runs with every test run, 100 runs when the report is published.
- **Proof:** planted defects.
- **By hand:** exploratory sessions, for what no program here judges: does it feel right?

## Test data

Replays in `replays/`, approved pictures in `baselines/`, both made by scripts and reviewed.

## Exit criteria

Lint and types clean; tests pass on Python 3.12, 3.13 and 3.14, on Windows and in the container;
no approved picture changes without approval; every planted defect caught.

## Not tested

Sound, real keyboards and timing, frame rate under load, macOS, other processors, screen sizes and
scaling, fun.
