"""What is on the screen agrees with itself, on every frame of a whole game.

No approved picture per frame: the checks are rules a player could state.
"""

import itertools
import re

import pytest
import vision
from driver import Build
from screens import BASELINES, replay

TOP_BAR = re.compile(r"LEVEL (\d)/3 BATTERY (\d)/(\d) LIVES (\d)")
Cells = set[tuple[int, int]]
DRONE_STEP = 8  # frames a drone stays on a cell


def on_grid(frame: vision.Image, sprite: vision.Image) -> Cells:
    cells = set()
    for x, y in vision.find(frame, sprite):
        assert x % 32 == 0, f"drawn off the grid at {x},{y}"
        assert (y - vision.HUD) % 32 == 0, f"drawn off the grid at {x},{y}"
        cells.add((x // 32, (y - vision.HUD) // 32))
    return cells


@pytest.fixture(scope="module")
def frames(executable: str, tmp_path_factory: pytest.TempPathFactory) -> list[vision.Image]:
    """Every frame of the winning replay except the last one, which is the end screen."""
    folder = tmp_path_factory.mktemp("on-screen")
    run = Build([executable], folder).run(replay("whole-game"), frames=folder / "frames")
    assert run.code == 0, run.log
    return [vision.load(path) for path in sorted((folder / "frames").glob("*.png"))[:-1]]


@pytest.fixture(scope="module")
def sprites() -> dict[str, vision.Image]:
    return {path.stem: vision.load(path) for path in (BASELINES / "sprites").glob("*.png")}


@pytest.fixture(scope="module")
def top_bars(frames: list[vision.Image]) -> list[tuple[int, int, int, int]]:
    """Level, batteries collected, batteries in the level and lives, as read from each frame."""
    glyphs = {
        ("/" if path.stem == "slash" else path.stem): vision.glyph(vision.load(path))
        for path in (BASELINES / "letters").glob("*.png")
    }
    bars = []
    for number, frame in enumerate(frames):
        line = vision.read_hud(frame, glyphs)
        found = TOP_BAR.fullmatch(line)
        assert found, f"frame {number}: the top bar reads {line!r}"
        level, collected, total, lives = map(int, found.groups())
        bars.append((level, collected, total, lives))
    return bars


def test_the_top_bar_counts_up_through_the_three_levels(
    top_bars: list[tuple[int, int, int, int]],
) -> None:
    levels = [level for level, *_ in top_bars]
    assert levels == sorted(levels)
    assert set(levels) == {1, 2, 3}
    for before, after in itertools.pairwise(top_bars):
        (level, collected, *_), (next_level, next_collected, *_) = before, after
        step = next_collected - collected
        assert step in (0, 1) if level == next_level else next_collected == 0
    assert {lives for *_, lives in top_bars} == {3}


def test_the_robot_and_the_drones_are_always_there(
    frames: list[vision.Image],
    sprites: dict[str, vision.Image],
    top_bars: list[tuple[int, int, int, int]],
) -> None:
    drones = {1: 1, 2: 2, 3: 4}
    short = 0  # frames in a row with a drone missing
    for number, (frame, (level, *_)) in enumerate(zip(frames, top_bars, strict=True)):
        assert len(on_grid(frame, sprites["robot"])) == 1, f"frame {number}"
        seen = len(on_grid(frame, sprites["drone"]))
        assert 1 <= seen <= drones[level], f"frame {number}: {seen} drones"
        # Two drones on one cell look like one, for as long as a drone stays put.
        short = short + 1 if seen < drones[level] else 0
        assert short <= DRONE_STEP, f"frame {number}: a drone has been missing for {short} frames"


def test_the_batteries_left_on_the_floor_match_the_top_bar(
    frames: list[vision.Image],
    sprites: dict[str, vision.Image],
    top_bars: list[tuple[int, int, int, int]],
) -> None:
    starts: dict[int, Cells] = {}
    for number, (frame, (level, collected, total, _)) in enumerate(
        zip(frames, top_bars, strict=True)
    ):
        visible = on_grid(frame, sprites["battery"])
        start = starts.setdefault(level, visible)
        assert len(start) == total, f"frame {number}: the level does not start with {total}"
        # A drone flying over a battery hides it.
        hidden = len((start - visible) & on_grid(frame, sprites["drone"]))
        left = total - collected
        assert len(visible) <= left <= len(visible) + hidden, f"frame {number}"


def test_the_exit_looks_open_only_when_every_battery_is_in(
    frames: list[vision.Image],
    sprites: dict[str, vision.Image],
    top_bars: list[tuple[int, int, int, int]],
) -> None:
    for number, (frame, (_, collected, total, _)) in enumerate(zip(frames, top_bars, strict=True)):
        shut, open_ = on_grid(frame, sprites["exit-shut"]), on_grid(frame, sprites["exit-open"])
        # The robot or a drone may stand on it, never more than one picture of it.
        assert len(shut) + len(open_) <= 1, f"frame {number}"
        assert not (open_ and collected < total), f"frame {number}: open too early"
        assert not (shut and collected == total), f"frame {number}: still shut"
