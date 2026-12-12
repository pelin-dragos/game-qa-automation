# Planted defects

Control: all 22 named tests pass on the unchanged code. **21 of 21 caught.**

Regenerate with `uv run python scripts/prove_defects.py --report docs`.

| Id | Planted defect | Result |
|---|---|---|
| D01 | Walls are not solid | caught: 2 of 2 named tests failed |
| D02 | Level 1 cannot be finished: the exit is walled in | caught: 2 of 2 named tests failed |
| D03 | The exit opens before every battery is collected | caught: 1 of 1 named tests failed |
| D04 | Touching a drone costs no life | caught: 2 of 2 named tests failed |
| D05 | A drone that flies into the robot is not noticed | caught: 1 of 1 named tests failed |
| D06 | The last life does not end the game | caught: 2 of 2 named tests failed |
| D07 | Drones fly through the walls inside the room | caught: 2 of 2 named tests failed |
| D08 | The seed is ignored | caught: 1 of 1 named tests failed |
| D09 | QUIT does nothing | caught: 1 of 1 named tests failed |
| D10 | Pausing crashes the game | caught: 2 of 2 named tests failed |
| D11 | SAVE says SAVED and writes nothing | caught: 1 of 1 named tests failed |
| D12 | Loading forgets when the drones move next | caught: 2 of 2 named tests failed |
| D13 | Loading brings every battery back | caught: 1 of 1 named tests failed |
| D14 | A broken save crashes the game | caught: 1 of 1 named tests failed |
| D15 | Saving on level 2 crashes | caught: 1 of 1 named tests failed |
| D16 | The top bar is pushed off the right edge | caught: 2 of 2 named tests failed |
| D17 | The battery counter is one too high | caught: 2 of 2 named tests failed |
| D18 | The exit always looks open | caught: 2 of 2 named tests failed |
| D19 | The robot is drawn 3 pixels off its cell | caught: 2 of 2 named tests failed |
| D20 | Batteries are a slightly darker green | caught: 2 of 2 named tests failed |
| D21 | The second menu entry is drawn where the third belongs | caught: 2 of 2 named tests failed |
