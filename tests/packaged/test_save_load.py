"""A save made by one run of the build and continued by the next."""

from pathlib import Path

import pytest
from driver import Build
from test_replays import recorded

SAVE_AND_QUIT = "PDE" + "DE" + "UE"  # pause, SAVE, MAIN MENU, QUIT
CONTINUE = "DE"


def keys_of(name: str) -> str:
    return "".join(recorded(name).split())


# Far enough for a drone to move, short of the end: the last frame must still show the room.
AFTERWARDS = 30


@pytest.mark.parametrize("cut", [1, 40, 150])
def test_a_saved_game_continues_as_if_never_stopped(game: Build, cut: int) -> None:
    keys = keys_of("whole-game")[: cut + AFTERWARDS]
    straight = game.run(keys)

    first = game.run(keys[:cut] + SAVE_AND_QUIT)
    assert first.code == 0, first.log
    assert "saved level=" in first.log
    second = game.run(CONTINUE + keys[cut:], seed=99)  # the save brings its own seed

    assert second.code == 0, second.log
    assert "loaded level=" in second.log
    assert straight.end.startswith("screen=playing")
    assert (second.end, second.last_frame) == (straight.end, straight.last_frame)


def test_a_broken_save_is_refused_without_a_crash(game: Build, tmp_path: Path) -> None:
    (tmp_path / "save.json").write_text('{"version": 1, "level": 99}', encoding="utf-8")
    run = game.run(CONTINUE)
    assert run.code == 0, run.log
    assert "load failed" in run.log
    assert run.end.startswith("screen=menu")
