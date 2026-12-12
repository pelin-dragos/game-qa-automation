"""The build's command line run as a player's machine would: a separate process, no window."""

import subprocess
import sys
from pathlib import Path

import pytest
from route import winning_replay


def run(folder: Path, keys: str, *extra: str) -> subprocess.CompletedProcess[str]:
    replay = folder / "replay.txt"
    replay.write_text(keys, encoding="utf-8")
    command = [sys.executable, "-m", "parcelbot", "--headless", "--inputs", str(replay)]
    command += ["--save", str(folder / "save.json"), *extra]
    return subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)


def facts(output: str) -> list[str]:
    return [line for line in output.splitlines() if "seconds=" not in line]


def test_two_runs_of_a_replay_give_the_same_frames(tmp_path: Path) -> None:
    first = run(tmp_path, "ERRRDDDLU", "--seed", "7", "--frames", str(tmp_path / "frames"))
    second = run(tmp_path, "ERRRDDDLU", "--seed", "7")
    assert first.returncode == 0, first.stderr
    assert facts(first.stdout) == facts(second.stdout)
    assert facts(run(tmp_path, "ERRRDDDL.", "--seed", "7").stdout) != facts(first.stdout)
    assert len(list((tmp_path / "frames").glob("*.png"))) == 9


@pytest.mark.parametrize("seed", [1, 7])
def test_the_whole_game_can_be_won(tmp_path: Path, seed: int) -> None:
    result = run(tmp_path, winning_replay(seed), "--seed", str(seed))
    assert result.returncode == 0, result.stderr
    assert "end screen=won level=3 lives=3" in result.stdout


def test_quitting_ends_the_run(tmp_path: Path) -> None:
    result = run(tmp_path, "UERRR")
    assert result.returncode == 0
    assert "quit frame=2" in result.stdout


def test_a_broken_replay_file_fails_the_run(tmp_path: Path) -> None:
    result = run(tmp_path, "XYZ")
    assert result.returncode == 2
    assert "unknown inputs" in result.stdout
