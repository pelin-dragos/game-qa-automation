"""The build's command line run as a player's machine would: a separate process, no window."""

import subprocess
import sys
from pathlib import Path


def run(replay: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, "-m", "parcelbot", "--headless", "--inputs", str(replay), *extra]
    return subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)


def facts(output: str) -> list[str]:
    return [line for line in output.splitlines() if "seconds=" not in line]


def test_two_runs_of_a_replay_give_the_same_frames(tmp_path: Path) -> None:
    replay = tmp_path / "replay.txt"
    replay.write_text("RRRDDDLU", encoding="utf-8")
    first = run(replay, "--seed", "7", "--frames", str(tmp_path / "frames"))
    second = run(replay, "--seed", "7")
    assert first.returncode == 0, first.stderr
    assert facts(first.stdout) == facts(second.stdout)
    assert facts(run(replay, "--seed", "8").stdout) != facts(first.stdout)
    assert len(list((tmp_path / "frames").glob("*.png"))) == 8


def test_a_broken_replay_file_fails_the_run(tmp_path: Path) -> None:
    replay = tmp_path / "replay.txt"
    replay.write_text("XYZ", encoding="utf-8")
    result = run(replay)
    assert result.returncode != 0
    assert "unknown inputs" in result.stderr
