# 3. Behaviour is tested on the packaged build

**Decision.** Smoke, replay, save, screen and exploration tests run the PyInstaller build, on
Linux and on Windows. Unit tests cover the rules in the source.

**Consequences.** What players would get is what is checked. Each run packages the game first.
