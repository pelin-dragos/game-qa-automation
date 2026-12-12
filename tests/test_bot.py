import random

from bot import explore, floor

from parcelbot.game import PARSED, Game, parse_inputs


def test_the_same_bot_seed_makes_the_same_inputs() -> None:
    first = explore(random.Random(3), 7, 2, 400)[0]
    assert explore(random.Random(3), 7, 2, 400)[0] == first
    assert explore(random.Random(4), 7, 2, 400)[0] != first
    assert parse_inputs(first) == first


def test_the_bot_goes_places_instead_of_bumping_about() -> None:
    covered = explore(random.Random(1), 1, 1, 1500)[1]
    assert len(covered.cells[0]) > len(floor(0)) * 0.6
    assert {"playing", "paused", "menu"} <= covered.screens


def test_the_bot_can_get_to_the_end_of_a_game() -> None:
    screens: set[str] = set()
    for number in range(10):
        screens |= explore(random.Random(number), number, 3, 1500)[1].screens
    assert "won" in screens


def test_the_inputs_replay_in_the_game() -> None:
    keys = explore(random.Random(2), 5, 1, 600)[0]
    game = Game(5)
    game.start_level(0)
    for key in keys:
        game.step(key)
    assert game.frame == len(keys)


def test_floor_leaves_out_the_walls() -> None:
    assert not floor(0) & PARSED[0].walls
    assert PARSED[0].exit in floor(0)
