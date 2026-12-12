"""The saved game: one JSON file, written whole or not at all."""

import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Protocol

VERSION = 1


class SaveError(Exception):
    """The saved game cannot be written or cannot be trusted."""


@dataclass(frozen=True)
class Snapshot:
    seed: int
    level: int
    lives: int
    clock: int
    robot: tuple[int, int]
    batteries: tuple[tuple[int, int], ...]
    drones: tuple[tuple[int, ...], ...]


class Saves(Protocol):
    def write(self, snapshot: Snapshot) -> None: ...

    def read(self) -> Snapshot | None: ...


class NoSaves:
    """Keeps nothing: for a game that is only looked at."""

    def write(self, snapshot: Snapshot) -> None:
        raise SaveError("there is nowhere to save")

    def read(self) -> Snapshot | None:
        return None


def _numbers(value: Any, length: int) -> tuple[int, ...]:
    if (
        not isinstance(value, list)
        or len(value) != length
        or any(type(v) is not int for v in value)
    ):
        raise SaveError(f"expected {length} whole numbers")
    return tuple(value)


@dataclass
class SaveFile:
    path: Path

    def write(self, snapshot: Snapshot) -> None:
        draft = self.path.with_name(self.path.name + ".tmp")
        try:
            draft.write_text(json.dumps({"version": VERSION, **asdict(snapshot)}), encoding="utf-8")
            os.replace(draft, self.path)
        except OSError as error:
            raise SaveError(str(error)) from error

    def read(self) -> Snapshot | None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as error:
            raise SaveError(str(error)) from error
        if not isinstance(data, dict) or data.get("version") != VERSION:
            raise SaveError("not a save of this version")
        try:
            seed, level, lives, clock = _numbers(
                [data["seed"], data["level"], data["lives"], data["clock"]], 4
            )
            x, y = _numbers(data["robot"], 2)
            batteries = tuple((bx, by) for bx, by in (_numbers(b, 2) for b in data["batteries"]))
            drones = tuple(_numbers(drone, 4) for drone in data["drones"])
        except (KeyError, TypeError) as error:
            raise SaveError(f"a part is missing or of the wrong kind: {error}") from error
        return Snapshot(seed, level, lives, clock, (x, y), batteries, drones)
