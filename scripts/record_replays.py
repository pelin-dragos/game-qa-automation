"""Writes the replays in `replays/`: run after a level or a rule changes on purpose.

    uv run python scripts/record_replays.py

The tests play these files against the build. They are kept in Git, not made during the test
run: a search done at test time would happily walk through a wall that stopped being solid.
"""

import logging
from pathlib import Path

from route import finish_level, winning_replay

from parcelbot.game import PARSED, Game

REPLAYS = Path(__file__).resolve().parent.parent / "replays"
SEED = 1


def write(name: str, keys: str) -> None:
    lines = [keys[start : start + 60] for start in range(0, len(keys), 60)]
    (REPLAYS / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    logging.disable(logging.CRITICAL)
    REPLAYS.mkdir(exist_ok=True)
    for number in range(len(PARSED)):
        game = Game(SEED)
        game.start_level(number)
        write(f"level{number + 1}", finish_level(game))
    write("whole-game", winning_replay(SEED))


if __name__ == "__main__":
    main()
