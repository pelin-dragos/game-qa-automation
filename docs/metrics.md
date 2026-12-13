# Metrics

Measured on 2026-12-12. Local: Windows 11. CI: GitHub runners, the first runs on `main`.

| Metric | Value |
|---|---|
| Tests | 108 |
| Full test run, local, game packaged included | 63 s |
| Test run in the Linux container | 40 s |
| Planted defects caught | 21 of 21 |
| Defects the exploration found in the game | 0 in 100 runs (145,597 inputs) |
| Floor visited by 100 runs | level 1: 99/99, level 2: 91/91, level 3: 73/74 |
| Planted crashes found by the exploration | 3 of 3, reproductions of 17, 62 and 242 inputs |
| Frame time, draw and hash | 1.5 ms |
| CI: lint and types | 19 s |
| CI: tests, per Python version | about 1 min |
| CI: Windows build | 1.5 min |
| CI: Linux container | 1.5 min |
| CI: planted defects | 5 min |
| CI: publish (long exploration and example report) | 8 min |
| Commit on `main` to published report | 13 min (one run) |

Flakiness was not measured over repeated runs. All tests are driven frame by frame, with no
waiting.
