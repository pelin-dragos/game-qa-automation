"""A defect report worth looking at: the game as it is gives the bot nothing to report.

    uv run python scripts/example_report.py reports/example-defect

Plants one defect of the catalogue, packages the game, lets the bot loose on it and puts the code
back. The page says that the defect was planted.
"""

import logging
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import build as package  # noqa: E402
from explore import run_exploration  # noqa: E402

from planted.catalogue import CATALOGUE  # noqa: E402

DEFECT = "D15"


def main(argv: list[str]) -> int:
    logging.disable(logging.CRITICAL)
    (defect,) = [entry for entry in CATALOGUE if entry.id == DEFECT]
    path = ROOT / defect.file
    original = path.read_bytes()
    text = original.decode("utf-8").replace("\r\n", "\n")
    if text.count(defect.find) != 1:
        raise SystemExit(f"{DEFECT} no longer applies")
    with tempfile.TemporaryDirectory() as work:
        try:
            path.write_bytes(text.replace(defect.find, defect.replace).encode("utf-8"))
            executable = str(package(Path(work)))
        finally:
            path.write_bytes(original)
        note = f"Example: the defect was planted on purpose ({defect.what.lower()})."
        found = run_exploration([executable], 20, 1500, 1, Path(argv[0]), note=note)
    return 0 if found else 1  # an example without a defect is no example


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
