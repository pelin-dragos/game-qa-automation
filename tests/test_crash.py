from pathlib import Path

import pytest

from parcelbot.__main__ import CRASHED, main
from parcelbot.game import Game


def test_an_unexpected_error_is_logged_with_what_replays_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def broken(game: Game, key: str) -> None:
        game.frame += 1
        raise ZeroDivisionError

    monkeypatch.setattr(Game, "step", broken)
    replay = tmp_path / "replay.txt"
    replay.write_text("E", encoding="utf-8")
    assert main(["--headless", "--inputs", str(replay), "--seed", "5"]) == CRASHED
    assert "crash seed=5 frame=1" in caplog.text
    assert "ZeroDivisionError" in caplog.text
