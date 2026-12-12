"""Every level can still be finished the way it was finished before."""

from pathlib import Path

import pytest
from driver import Build

REPLAYS = Path(__file__).resolve().parents[2] / "replays"


def recorded(name: str) -> str:
    return (REPLAYS / f"{name}.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("level", [1, 2, 3])
def test_the_recorded_replay_finishes_the_level(game: Build, level: int) -> None:
    run = game.run(recorded(f"level{level}"), level=level)
    assert run.code == 0, run.log
    assert f"level={level} done" in run.log
    assert " hit " not in run.log


def test_the_recorded_replay_wins_the_whole_game(game: Build) -> None:
    run = game.run(recorded("whole-game"))
    assert run.code == 0, run.log
    assert run.end.startswith("screen=won level=3 lives=3")
