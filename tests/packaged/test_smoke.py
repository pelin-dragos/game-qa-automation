"""Is this build worth testing further? Seconds, and nothing else runs on a build that fails."""

from pathlib import Path

from driver import Build


def test_the_build_starts_a_game_and_quits(game: Build, tmp_path: Path) -> None:
    frames = tmp_path / "frames"
    # Menu, new game, one step, pause, to the main menu, quit.
    run = game.run("ERPUEUE", frames=frames)
    assert run.code == 0, run.log
    assert "level=1 start" in run.log
    assert "quit frame=7" in run.log
    assert len(list(frames.glob("*.png"))) == 6
    assert "ERROR" not in run.log
    assert "Traceback" not in run.log
