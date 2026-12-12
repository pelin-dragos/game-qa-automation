"""A short round of the bot on every test run; the long one is `scripts/explore.py`."""

from pathlib import Path

from explore import run_exploration


def test_a_short_exploration_finds_nothing(executable: str, tmp_path: Path) -> None:
    found = run_exploration([executable], runs=6, length=600, seed=1, out=tmp_path / "report")
    assert [defect.signature for defect in found] == []
    assert (tmp_path / "report" / "index.html").exists()
