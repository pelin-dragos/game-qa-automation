"""The rules and the screens, with no drawing and no clock.

One input is one frame: `U D L R` move, `.` nothing, `E` confirm, `P` pause. The same seed and the
same inputs give the same game. Every field is immutable, so `copy.copy` is a full snapshot.
"""

import logging
import random
from dataclasses import dataclass, field
from enum import StrEnum
from typing import NamedTuple

from parcelbot.levels import LEVELS
from parcelbot.save import NoSaves, SaveError, Saves, Snapshot

log = logging.getLogger("parcelbot")

WIDTH, HEIGHT = 16, 10
MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
INPUTS = frozenset(MOVES) | {".", "E", "P"}
LIVES = 3
DRONE_PERIOD = 8  # frames between two drone moves

Cell = tuple[int, int]


class Drone(NamedTuple):
    x: int
    y: int
    dx: int
    dy: int


class Level(NamedTuple):
    start: Cell
    exit: Cell
    walls: frozenset[Cell]
    batteries: frozenset[Cell]
    drones: tuple[tuple[Cell, str], ...]


class Screen(StrEnum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    WON = "won"
    LOST = "lost"


MAIN_MENU = ("NEW GAME", "CONTINUE", "QUIT")
PAUSE_MENU = ("RESUME", "SAVE", "MAIN MENU")


def read_level(text: str) -> Level:
    rows = text.split()
    if len(rows) != HEIGHT or any(len(row) != WIDTH for row in rows):
        raise ValueError(f"a level is {WIDTH}x{HEIGHT}")
    cells = {(x, y): char for y, row in enumerate(rows) for x, char in enumerate(row)}

    def all_of(wanted: str) -> list[Cell]:
        return [cell for cell, char in cells.items() if char == wanted]

    (start,), (exit_,) = all_of("R"), all_of("X")
    drones = tuple((cell, char) for cell, char in cells.items() if char in "hv")
    return Level(start, exit_, frozenset(all_of("#")), frozenset(all_of("B")), drones)


PARSED = tuple(read_level(text) for text in LEVELS)


@dataclass
class Game:
    seed: int = 1
    saves: Saves = field(default_factory=NoSaves)
    screen: Screen = Screen.MENU
    choice: int = 0
    message: str = ""
    quit: bool = False
    frame: int = 0
    number: int = 0  # index of the level in play
    lives: int = LIVES
    clock: int = 0
    robot: Cell = (1, 1)
    batteries: frozenset[Cell] = frozenset()
    drones: tuple[Drone, ...] = ()

    @property
    def level(self) -> Level:
        return PARSED[self.number]

    def new_game(self) -> None:
        self.lives = LIVES
        self.start_level(0)

    def start_level(self, number: int) -> None:
        self.number = number
        level = self.level
        # The seed decides which way each drone sets off.
        rng = random.Random(f"{self.seed}:{number}")
        drones = []
        for (x, y), axis in level.drones:
            way = rng.choice((-1, 1))
            drones.append(Drone(x, y, way, 0) if axis == "h" else Drone(x, y, 0, way))
        self.robot, self.batteries, self.drones = level.start, level.batteries, tuple(drones)
        self.clock = 0
        self.screen = Screen.PLAYING
        log.info("level=%d start frame=%d lives=%d", number + 1, self.frame, self.lives)

    def step(self, key: str) -> None:
        if key not in INPUTS:
            raise ValueError(f"unknown input: {key}")
        self.frame += 1
        match self.screen:
            case Screen.MENU:
                self._menu(key)
            case Screen.PAUSED:
                self._paused(key)
            case Screen.PLAYING:
                self._playing(key)
            case Screen.WON | Screen.LOST:
                if key == "E":
                    self._open(Screen.MENU)

    def _open(self, screen: Screen) -> None:
        self.screen, self.choice, self.message = screen, 0, ""

    def _choose(self, key: str, items: tuple[str, ...]) -> str | None:
        """Moves the selection; returns the item when it is confirmed."""
        if key in ("U", "D"):
            self.choice = (self.choice + MOVES[key][1]) % len(items)
            self.message = ""
        return items[self.choice] if key == "E" else None

    def _menu(self, key: str) -> None:
        match self._choose(key, MAIN_MENU):
            case "NEW GAME":
                self.new_game()
            case "CONTINUE":
                self._load()
            case "QUIT":
                self.quit = True
                log.info("quit frame=%d", self.frame)

    def _paused(self, key: str) -> None:
        if key == "P":
            self.screen = Screen.PLAYING
            return
        match self._choose(key, PAUSE_MENU):
            case "RESUME":
                self.screen = Screen.PLAYING
            case "SAVE":
                self._save()
            case "MAIN MENU":
                self._open(Screen.MENU)

    def _playing(self, key: str) -> None:
        if key == "P":
            self._open(Screen.PAUSED)
            return
        if key in MOVES:
            dx, dy = MOVES[key]
            target = (self.robot[0] + dx, self.robot[1] + dy)
            if target not in self.level.walls:
                self.robot = target
        if self._caught():
            return
        self.clock = (self.clock + 1) % DRONE_PERIOD
        if self.clock == 0:
            self.drones = tuple(self._moved(drone) for drone in self.drones)
            if self._caught():
                return
        if self.robot in self.batteries:
            self.batteries = self.batteries - {self.robot}
            log.info(
                "battery at=%d,%d left=%d frame=%d", *self.robot, len(self.batteries), self.frame
            )
        if self.robot == self.level.exit and not self.batteries:
            self._finish_level()

    def _moved(self, drone: Drone) -> Drone:
        """One cell further; turns round at a wall or at the exit."""
        blocked = self.level.walls | {self.level.exit}
        x, y, dx, dy = drone
        if (x + dx, y + dy) in blocked:
            dx, dy = -dx, -dy
            if (x + dx, y + dy) in blocked:
                return Drone(x, y, dx, dy)
        return Drone(x + dx, y + dy, dx, dy)

    def _caught(self) -> bool:
        if all((drone.x, drone.y) != self.robot for drone in self.drones):
            return False
        self.lives -= 1
        log.info("hit at=%d,%d lives=%d frame=%d", *self.robot, self.lives, self.frame)
        if self.lives:
            self.start_level(self.number)
        else:
            self._open(Screen.LOST)
            log.info("game over frame=%d", self.frame)
        return True

    def _finish_level(self) -> None:
        log.info("level=%d done frame=%d", self.number + 1, self.frame)
        if self.number + 1 < len(PARSED):
            self.start_level(self.number + 1)
        else:
            self._open(Screen.WON)
            log.info("won frame=%d", self.frame)

    def _save(self) -> None:
        snapshot = Snapshot(
            self.seed,
            self.number,
            self.lives,
            self.clock,
            self.robot,
            tuple(sorted(self.batteries)),
            tuple(tuple(drone) for drone in self.drones),
        )
        try:
            self.saves.write(snapshot)
        except SaveError as error:
            self.message = "SAVE FAILED"
            log.warning("save failed: %s", error)
            return
        self.message = "SAVED"
        log.info("saved level=%d frame=%d", self.number + 1, self.frame)

    def _load(self) -> None:
        try:
            snapshot = self.saves.read()
            if snapshot is not None:
                self._restore(snapshot)
        except SaveError as error:
            self.message = "SAVE IS BROKEN"
            log.warning("load failed: %s", error)
            return
        if snapshot is None:
            self.message = "NO SAVE"
        else:
            log.info("loaded level=%d frame=%d", self.number + 1, self.frame)

    def _restore(self, saved: Snapshot) -> None:
        """Takes a saved game only if it could have come from this game."""
        if not (0 <= saved.level < len(PARSED) and 1 <= saved.lives <= LIVES):
            raise SaveError("no such level or number of lives")
        level = PARSED[saved.level]
        drones = tuple(Drone(*values) for values in saved.drones)
        standing = [saved.robot, *((drone.x, drone.y) for drone in drones)]
        if (
            not 0 <= saved.clock < DRONE_PERIOD
            or not set(saved.batteries) <= level.batteries
            or len(drones) != len(level.drones)
            or any((d.dx, d.dy) not in MOVES.values() for d in drones)
            or any(not (0 <= x < WIDTH and 0 <= y < HEIGHT) for x, y in standing)
            or any(cell in level.walls for cell in standing)
        ):
            raise SaveError("the saved state does not fit the level")
        self.seed, self.number, self.lives = saved.seed, saved.level, saved.lives
        self.clock, self.robot, self.drones = saved.clock, saved.robot, drones
        self.batteries = frozenset(saved.batteries)
        self.screen, self.message = Screen.PLAYING, ""


def parse_inputs(text: str) -> str:
    """The inputs of a replay file; line breaks and spaces only make it readable."""
    keys = "".join(text.split())
    unknown = sorted(set(keys) - INPUTS)
    if unknown:
        raise ValueError(f"unknown inputs: {''.join(unknown)}")
    return keys
