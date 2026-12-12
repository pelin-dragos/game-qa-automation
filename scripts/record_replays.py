"""Writes the replays in `replays/`: run after a level or a rule changes on purpose.

    uv run python scripts/record_replays.py

The tests play these files against the build. They are kept in Git, not made during the test
run: a search done at test time would happily walk through a wall that stopped being solid.
"""

import logging
from pathlib import Path

from route import finish_level, winning_replay

from parcelbot.game import PARSED, Game, Screen

REPLAYS = Path(__file__).resolve().parent.parent / "replays"
SEED = 1


def write(name: str, keys: str) -> None:
    lines = [keys[start : start + 60] for start in range(0, len(keys), 60)]
    (REPLAYS / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def losing_replay(seed: int) -> str:
    """Goes to the drone's row on level 1 and waits there, until the lives are gone."""
    game = Game(seed)
    game.start_level(0)
    keys = ""
    while game.screen is Screen.PLAYING:
        lives = game.lives
        for key in "DDDDD":
            game.step(key)
            keys += key
        while game.lives == lives:
            game.step(".")
            keys += "."
    return keys


def main() -> None:
    logging.disable(logging.CRITICAL)
    REPLAYS.mkdir(exist_ok=True)
    for number in range(len(PARSED)):
        game = Game(SEED)
        game.start_level(number)
        write(f"level{number + 1}", finish_level(game))
    write("whole-game", winning_replay(SEED))
    write("game-over", losing_replay(SEED))


if __name__ == "__main__":
    main()
