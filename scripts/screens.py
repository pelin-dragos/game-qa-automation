"""The screens that have an approved picture, and how the build is brought to each."""

from dataclasses import dataclass
from pathlib import Path

from driver import Build

ROOT = Path(__file__).resolve().parent.parent
BASELINES = ROOT / "baselines"


def replay(name: str) -> str:
    return "".join((ROOT / "replays" / f"{name}.txt").read_text(encoding="utf-8").split())


@dataclass(frozen=True)
class Shot:
    keys: str
    level: int | None = None


SHOTS = {
    "menu": Shot("."),
    "menu-no-save": Shot("DE"),
    "level1": Shot(".", level=1),
    "level2": Shot(".", level=2),
    "level3": Shot(".", level=3),
    "level1-one-battery": Shot("DRR", level=1),
    "paused": Shot("P", level=1),
    "paused-saved": Shot("PDE", level=1),
    "won": Shot(replay("whole-game")),
    "game-over": Shot(replay("game-over"), level=1),
}


def take(build: Build, name: str, frames: Path) -> Path:
    """Plays the shot and returns the picture of its last frame."""
    shot = SHOTS[name]
    run = build.run(shot.keys, level=shot.level, frames=frames)
    if run.code != 0:
        raise AssertionError(f"the build failed on the way to {name}:\n{run.log}")
    return frames / f"{len(shot.keys) - 1:05}.png"
