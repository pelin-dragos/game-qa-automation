"""Finds inputs that finish a level without being caught, by searching the game itself.

uv run python scripts/route.py --seed 7    # prints a replay that wins the whole game
"""

import argparse
import copy
import logging

from parcelbot.game import PARSED, Game, Screen

KEYS = "UDLR."


def finish_level(game: Game) -> str:
    """The shortest inputs that complete the level in play; the game is left after them."""
    level, lives = game.number, game.lives
    frontier: list[tuple[Game, str]] = [(copy.copy(game), "")]
    seen = set()
    while frontier:
        following = []
        for state, path in frontier:
            for key in KEYS:
                after = copy.copy(state)
                after.step(key)
                if after.lives < lives:
                    continue
                if after.number != level or after.screen is Screen.WON:
                    for done in path + key:
                        game.step(done)
                    return path + key
                mark = (after.robot, after.batteries, after.drones, after.clock)
                if mark not in seen:
                    seen.add(mark)
                    following.append((after, path + key))
        frontier = following
    raise RuntimeError(f"level {level + 1} cannot be finished with seed {game.seed}")


def winning_replay(seed: int) -> str:
    """From the main menu to the end of the last level."""
    game = Game(seed)
    game.step("E")
    return "E" + "".join(finish_level(game) for _ in PARSED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=1)
    logging.disable(logging.CRITICAL)
    print(winning_replay(parser.parse_args().seed))
