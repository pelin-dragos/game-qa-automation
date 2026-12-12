"""Shows how the screens differ from the approved pictures; with `--write`, approves them.

docker compose run --rm approve                 # what changed? pictures in reports/diff
docker compose run --rm approve --write         # after looking: make it the new truth
"""

import argparse
import logging
import sys
import tempfile
from pathlib import Path

import pygame
import vision
from driver import Build
from screens import BASELINES, ROOT, SHOTS, take

from parcelbot.game import Drone, Game
from parcelbot.render import SIZE, TEXT, draw, text

# The letters the top bar uses, each with a file name.
LETTERS = {**{c: c for c in "ABEILRSTVY012345"}, "/": "slash"}


def _to_vision(surface: pygame.Surface, folder: Path) -> vision.Image:
    pygame.image.save(surface, folder / "drawn.png")
    return vision.load(folder / "drawn.png")


def sprites(folder: Path) -> dict[str, vision.Image]:
    """One tile of each thing, cut from a room that holds exactly that."""
    game = Game()
    game.step("E")
    cells = {"robot": (4, 1), "drone": (5, 1), "battery": (3, 1)}
    assert not set(cells.values()) & game.level.walls, "a sprite must be cut from plain floor"
    game.drones = (Drone(*cells["drone"], 1, 0),)
    game.batteries = frozenset({cells["battery"]})
    game.robot = cells["robot"]
    surface = pygame.Surface(SIZE)

    def tile(cell: tuple[int, int]) -> vision.Image:
        draw(surface, game)
        x, y = cell[0] * 32, vision.HUD + cell[1] * 32
        return _to_vision(surface, folder)[y : y + 32, x : x + 32].copy()

    found = {name: tile(cell) for name, cell in cells.items()}
    found["exit-shut"] = tile(game.level.exit)
    game.batteries = frozenset()
    found["exit-open"] = tile(game.level.exit)
    return found


def letters(folder: Path) -> dict[str, vision.Image]:
    found = {}
    for character, name in LETTERS.items():
        surface = pygame.Surface((24, 28))
        text(surface, character, 4, x=4, colour=TEXT)
        found[name] = _to_vision(surface, folder)
    return found


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="approve what the game shows now")
    write = parser.parse_args().write
    logging.disable(logging.CRITICAL)
    changed = []
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        build = Build([sys.executable, "-m", "parcelbot"], work)
        current = {f"sprites/{name}": image for name, image in sprites(work).items()}
        current |= {f"letters/{name}": image for name, image in letters(work).items()}
        for name in SHOTS:
            current[f"screens/{name}"] = vision.load(take(build, name, work / name))
    for name, image in current.items():
        path = BASELINES / f"{name}.png"
        difference = vision.compare(vision.load(path), image) if path.exists() else None
        if path.exists() and difference is None:
            continue
        changed.append(name)
        print(f"{name}: {difference or 'no approved picture yet'}")
        if difference is not None:
            vision.save(ROOT / "reports" / "diff" / f"{name}.png", difference.picture)
        if write:
            vision.save(path, image)
    print(f"{len(changed)} changed" + (", approved" if write and changed else ""))
    return 1 if changed and not write else 0


if __name__ == "__main__":
    sys.exit(main())
