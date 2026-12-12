from collections.abc import Callable

import pytest

from parcelbot.game import DRONE_PERIOD, LIVES, PARSED, Drone, Game, Screen, parse_inputs

Start = Callable[..., Game]


def press(game: Game, keys: str) -> Game:
    for key in keys:
        game.step(key)
    return game


def test_a_wall_stops_the_robot(playing: Start) -> None:
    assert press(playing(), "U").robot == PARSED[0].start


def test_a_battery_is_collected_once(playing: Start) -> None:
    game = playing()
    game.batteries = frozenset({(2, 1), (5, 5)})
    press(game, "RLR")
    assert game.batteries == {(5, 5)}


def test_the_exit_is_shut_until_every_battery_is_collected(playing: Start) -> None:
    game = playing()
    game.robot = (game.level.exit[0] - 1, game.level.exit[1])
    press(game, "R")
    assert (game.number, game.robot) == (0, game.level.exit)


def test_the_exit_leads_to_the_next_level_and_keeps_the_lives(playing: Start) -> None:
    game = playing()
    game.lives, game.batteries = 2, frozenset()
    game.robot = (game.level.exit[0] - 1, game.level.exit[1])
    press(game, "R")
    assert (game.number, game.lives, game.robot) == (1, 2, PARSED[1].start)
    assert game.batteries == PARSED[1].batteries


def test_the_last_exit_wins_the_game(playing: Start) -> None:
    game = playing()
    game.start_level(len(PARSED) - 1)
    game.drones, game.batteries = (), frozenset()
    game.robot = (game.level.exit[0] - 1, game.level.exit[1])
    press(game, "R")
    assert game.screen is Screen.WON
    assert press(game, "E").screen is Screen.MENU


def test_walking_into_a_drone_costs_a_life_and_restarts_the_level(playing: Start) -> None:
    game = playing(Drone(3, 1, 1, 0))
    press(game, "RR")
    assert (game.lives, game.robot, game.screen) == (LIVES - 1, PARSED[0].start, Screen.PLAYING)


def test_a_drone_flying_into_the_robot_costs_a_life(playing: Start) -> None:
    game = playing(Drone(2, 1, -1, 0))
    press(game, "." * (DRONE_PERIOD - 1))
    assert game.lives == LIVES
    press(game, ".")
    assert game.lives == LIVES - 1


def test_the_last_life_ends_the_game(playing: Start) -> None:
    game = playing(Drone(2, 1, 0, 1))
    game.lives = 1
    press(game, "R")
    assert game.screen is Screen.LOST


def test_a_drone_turns_round_at_a_wall(playing: Start) -> None:
    game = playing(Drone(14, 3, 1, 0))
    press(game, "." * DRONE_PERIOD)
    assert game.drones == (Drone(13, 3, -1, 0),)


def test_a_drone_turns_round_at_a_wall_inside_the_room(playing: Start) -> None:
    assert (7, 1) in PARSED[0].walls
    game = playing(Drone(6, 1, 1, 0))
    press(game, "." * DRONE_PERIOD)
    assert game.drones == (Drone(5, 1, -1, 0),)


def test_nothing_moves_while_paused(playing: Start) -> None:
    game = playing(Drone(5, 3, 1, 0))
    press(game, "PRRRR" + "." * 3 * DRONE_PERIOD)
    assert (game.screen, game.robot, game.drones) == (
        Screen.PAUSED,
        PARSED[0].start,
        (Drone(5, 3, 1, 0),),
    )
    assert press(game, "P").screen is Screen.PLAYING


def test_the_pause_menu_leads_back_to_the_main_menu(playing: Start) -> None:
    assert press(playing(), "PUE").screen is Screen.MENU


def test_quit_is_in_the_main_menu() -> None:
    assert press(Game(), "UE").quit


def test_the_seed_decides_which_way_drones_set_off() -> None:
    rooms = set()
    for seed in range(20):
        game = Game(seed)
        game.step("E")
        rooms.add(game.drones)
    assert rooms == {(Drone(7, 6, -1, 0),), (Drone(7, 6, 1, 0),)}


@pytest.mark.parametrize("number", range(len(PARSED)))
def test_each_level_is_walled_in_and_has_batteries(number: int) -> None:
    level = PARSED[number]
    assert {(x, y) for x in range(16) for y in (0, 9)} <= level.walls
    assert {(x, y) for x in (0, 15) for y in range(10)} <= level.walls
    assert level.batteries
    assert level.drones


def test_replay_text_may_be_broken_into_lines() -> None:
    assert parse_inputs("ERR D\n.LP") == "ERRD.LP"


def test_an_unknown_input_is_refused() -> None:
    with pytest.raises(ValueError, match="unknown inputs: X"):
        parse_inputs("RXR")
    with pytest.raises(ValueError, match="unknown input: X"):
        Game().step("X")
