import json
from pathlib import Path
from typing import Any

import pytest

from parcelbot.game import Game, Screen
from parcelbot.save import SaveFile


def press(game: Game, keys: str) -> Game:
    for key in keys:
        game.step(key)
    return game


def saved_game(path: Path) -> Game:
    """Level 1, a few steps in, saved from the pause menu."""
    return press(Game(3, SaveFile(path)), "E" + "RRRDD" + "PDE")


def state(game: Game) -> tuple[object, ...]:
    return (
        game.seed,
        game.number,
        game.lives,
        game.clock,
        game.robot,
        game.batteries,
        game.drones,
    )


def test_continue_brings_back_exactly_what_was_saved(tmp_path: Path) -> None:
    saved = saved_game(tmp_path / "save.json")
    assert saved.message == "SAVED"
    loaded = press(Game(99, SaveFile(tmp_path / "save.json")), "DE")
    assert loaded.screen is Screen.PLAYING
    assert state(loaded) == state(saved)


def test_continue_without_a_save_says_so(tmp_path: Path) -> None:
    game = press(Game(saves=SaveFile(tmp_path / "none.json")), "DE")
    assert (game.screen, game.message) == (Screen.MENU, "NO SAVE")


@pytest.mark.parametrize(
    "damage",
    [
        {"version": 2},
        {"level": 9},
        {"lives": 0},
        {"lives": "3"},
        {"robot": [0, 0]},
        {"robot": [1]},
        {"batteries": [[1, 1]]},
        {"drones": []},
        {"drones": [[7, 6, 5, 0]]},
        {"clock": 8},
        {"seed": None},
    ],
    ids=lambda damage: f"{next(iter(damage))}={next(iter(damage.values()))}",
)
def test_a_save_that_does_not_fit_is_refused(tmp_path: Path, damage: dict[str, Any]) -> None:
    path = tmp_path / "save.json"
    saved_game(path)
    path.write_text(json.dumps(json.loads(path.read_text()) | damage), encoding="utf-8")
    game = press(Game(saves=SaveFile(path)), "DE")
    assert (game.screen, game.message) == (Screen.MENU, "SAVE IS BROKEN")


@pytest.mark.parametrize("content", ["", "{", "[1]", '{"version": 1}'])
def test_a_damaged_file_is_refused(tmp_path: Path, content: str) -> None:
    path = tmp_path / "save.json"
    path.write_text(content, encoding="utf-8")
    assert press(Game(saves=SaveFile(path)), "DE").message == "SAVE IS BROKEN"


def test_a_save_that_cannot_be_written_is_reported(tmp_path: Path) -> None:
    game = saved_game(tmp_path / "no-such-folder" / "save.json")
    assert (game.screen, game.message) == (Screen.PAUSED, "SAVE FAILED")
