from collections.abc import Callable

import pytest

from parcelbot.game import Drone, Game


@pytest.fixture
def playing() -> Callable[..., Game]:
    """A game on level 1 with the drones taken away, unless a test places its own."""

    def start(*drones: Drone, seed: int = 1) -> Game:
        game = Game(seed)
        game.step("E")
        game.drones = drones
        return game

    return start
