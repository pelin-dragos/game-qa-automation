# Stage 1: foundation and spike

2026-12-12. Windows 11 and `python:3.14-slim` in Docker 29.9.3; pygame-ce 2.5.8 (SDL 2.32.10).
Repeat with `uv run python scripts/spike.py`.

## Question 1: are the frames the same everywhere?

A 600-move replay, seed 7, hashing every frame:

| Run | Same frames |
|---|---|
| Windows, from source | reference |
| Windows, packaged build | yes |
| Linux container, from source | yes |
| Linux container, packaged build | yes |

Text drawn with pygame's bundled font was **not** identical between Windows and Linux, so the game
draws text with its own 3x5 font. So far only plain shapes and that font are drawn; images and
anti-aliased drawing would need the check again.

## Question 2: how long does it take?

| | Windows | Linux container |
|---|---|---|
| Per frame (draw and hash) | 1.5 ms | 1.4 ms |
| 600-move run, whole process | 1.3 s | 1.0 s |
| Packaging with PyInstaller | 17 s | 7 s |

One run on one laptop; not a benchmark.

## Question 3: does a packaged build run without a display?

Yes, on both systems, with SDL's `dummy` video driver.

## Decisions taken from this

- Visual baselines (stage 4) can be exact pixel comparisons. They are still made in the container,
  so that one place decides what is right.
- Replays can run in CI without a virtual display.

## Not checked

Playing in a real window with a keyboard (only that the loop ends on quit, without a display),
macOS, and a different processor architecture.
