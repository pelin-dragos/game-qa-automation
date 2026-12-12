import pytest

from parcelbot.game import BATTERIES, HEIGHT, WIDTH, Game, parse_inputs


def test_same_seed_gives_the_same_room() -> None:
    assert (Game(7).walls, Game(7).batteries) == (Game(7).walls, Game(7).batteries)
    assert Game(7).walls != Game(8).walls


def test_a_wall_stops_the_robot() -> None:
    game = Game(7)
    game.step("U")
    assert game.robot == (1, 1)


def test_walking_onto_a_battery_collects_it_once() -> None:
    game = Game(7)
    game.batteries = {(2, 1)}
    game.walls = game.walls - {(2, 1)}
    for move in "RLR":
        game.step(move)
    assert (game.collected, game.batteries, game.frame) == (1, set(), 3)


@pytest.mark.parametrize("seed", [0, 1, 7, 99])
def test_batteries_are_inside_the_room_and_not_in_walls(seed: int) -> None:
    game = Game(seed)
    assert len(game.batteries) == BATTERIES
    assert not game.batteries & game.walls
    assert all(0 < x < WIDTH - 1 and 0 < y < HEIGHT - 1 for x, y in game.batteries)


def test_replay_text_may_be_broken_into_lines() -> None:
    assert parse_inputs("RR D\n.L") == "RRD.L"


def test_an_unknown_input_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown inputs: X"):
        parse_inputs("RXR")
