"""Looks at frames the way a player does: what is where, what the top bar says, what changed."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from numpy.typing import NDArray

Image = NDArray[np.uint8]

HUD = 32  # height of the top bar
GAP = 8  # empty columns wider than this are a space in the top bar
# Squared difference under which a sprite is "there": one wrong pixel is already thousands.
SAME = 500.0


def load(path: Path) -> Image:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise FileNotFoundError(f"no readable image at {path}")
    return np.asarray(image, dtype=np.uint8)


def save(path: Path, image: Image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(path), image):
        raise OSError(f"could not write {path}")


def find(frame: Image, sprite: Image) -> list[tuple[int, int]]:
    """Top left corners where the sprite is, ignoring whatever shows around its shape.

    The sprite is a tile drawn on plain floor; the colour of its corner is the floor.
    """
    mask = (sprite != sprite[0, 0]).any(axis=2).astype(np.uint8)
    masks = cv2.merge([mask, mask, mask])
    scores = cv2.matchTemplate(frame, sprite, cv2.TM_SQDIFF, mask=masks)
    rows, columns = np.where(scores < SAME)
    return sorted((int(x), int(y)) for x, y in zip(columns, rows, strict=True))


def _ink(image: Image) -> NDArray[np.bool_]:
    """The light text pixels."""
    return np.asarray((image > 200).all(axis=2))


def _letters(ink: NDArray[np.bool_]) -> list[tuple[int, int]]:
    """The first and last-plus-one column of each run of columns that hold text."""
    used = np.concatenate(([False], ink.any(axis=0), [False]))
    edges = np.flatnonzero(used[1:] != used[:-1])
    return [(int(a), int(b)) for a, b in zip(edges[::2], edges[1::2], strict=True)]


def glyph(image: Image) -> NDArray[np.bool_]:
    """The shape of the text in an image, cut to its own edges."""
    ink = _ink(image)
    rows, columns = np.flatnonzero(ink.any(axis=1)), np.flatnonzero(ink.any(axis=0))
    return ink[rows[0] : rows[-1] + 1, columns[0] : columns[-1] + 1]


def read_hud(frame: Image, glyphs: dict[str, NDArray[np.bool_]]) -> str:
    """The top bar as text; a shape that is no known letter reads as `?`."""
    ink = _ink(frame[:HUD])
    rows = np.flatnonzero(ink.any(axis=1))
    if not rows.size:
        return ""
    ink = ink[rows[0] : rows[-1] + 1]
    text, previous = "", None
    for start, end in _letters(ink):
        if previous is not None and start - previous > GAP:
            text += " "
        shape = ink[:, start:end]
        text += next((c for c, g in glyphs.items() if np.array_equal(g, shape)), "?")
        previous = end
    return text


@dataclass(frozen=True)
class Difference:
    pixels: int
    box: tuple[int, int, int, int]  # x, y, width, height
    picture: Image  # expected, actual, and actual with the change marked

    def __str__(self) -> str:
        x, y, width, height = self.box
        return f"{self.pixels} pixels differ, within {width}x{height} at {x},{y}"


def compare(expected: Image, actual: Image) -> Difference | None:
    if expected.shape != actual.shape:
        raise ValueError(f"sizes differ: expected {expected.shape}, got {actual.shape}")
    changed = (cv2.absdiff(expected, actual) != 0).any(axis=2)
    if not changed.any():
        return None
    x, y, width, height = cv2.boundingRect(changed.astype(np.uint8))
    marked = (actual // 3).astype(np.uint8)
    marked[changed] = (255, 0, 255)
    cv2.rectangle(marked, (x - 2, y - 2), (x + width + 1, y + height + 1), (0, 255, 255), 2)
    gap = np.full((expected.shape[0], 8, 3), 255, dtype=np.uint8)
    picture = np.hstack([expected, gap, actual, gap, marked])
    return Difference(int(changed.sum()), (x, y, width, height), picture)
