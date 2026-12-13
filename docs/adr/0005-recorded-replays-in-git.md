# 5. Replays are files in Git

**Decision.** The inputs that finish each level are recorded by a script and committed.

**Consequences.** A test keeps expecting the old behaviour. A search made during the test run
would have walked through a wall that stopped being solid. A level changed on purpose needs new
recordings.
