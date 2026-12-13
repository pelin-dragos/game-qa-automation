# 4. Screens are compared exactly, with pictures approved in a container

**Context.** Frames drawn with plain shapes and our own font were identical on Windows and Linux;
pygame's bundled font was not.

**Decision.** Compare pixel for pixel. Make and approve pictures in one Linux container.

**Consequences.** No tolerance to tune. Any change of looks, or of Python's image, needs a person
to look and approve.
