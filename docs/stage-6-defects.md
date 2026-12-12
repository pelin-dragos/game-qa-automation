# Stage 6: planted defects

2026-12-12. The catalogue is `planted/catalogue.py`, written before the proof was run; the results
are in [planted-defects.md](planted-defects.md).

## How the proof works

1. **Control:** every named test passes on the unchanged code (22 tests).
2. **Each defect:** change one place, run the named tests, require every one to fail, put the code
   back. A failure that only means the code no longer runs, or could not be packaged, does not
   count.

## What the first run showed

20 of 21. The one that escaped, *drones fly through walls*, was a gap in the tests: the rule test
only checked the outer wall, never a wall inside the room. A test for that was added, the defect
was reworded to say exactly what it breaks, and all 21 are caught.

## What this does not say

The defects were written by the author of the tests, knowing the tests. 21 of 21 shows that each
test can fail for the reason it exists, not that the suite would catch any defect.
