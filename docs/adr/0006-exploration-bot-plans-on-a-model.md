# 6. The exploration bot plans on its own copy of the game

**Decision.** The bot heads for floor it has not visited, using the game's own rules, and hands the
build a list of inputs. A failure is a crash, a hang, a silent exit or a refused save.

**Consequences.** It reaches nearly every cell, which random keys do not. It judges nothing else:
a wrong rule changes its plan and passes unnoticed.
