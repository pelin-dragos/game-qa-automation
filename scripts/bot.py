"""Makes up inputs nobody wrote a test for.

The bot plans on its own copy of the game, so that it heads for places it has not been instead of
bumping into the same wall. The build under test only ever sees the finished list of inputs.
"""

import random
from collections import deque
from dataclasses import dataclass, field

from parcelbot.game import MAIN_MENU, MOVES, PARSED, Cell, Game, Screen
from parcelbot.save import Snapshot


class MemorySaves:
    def __init__(self) -> None:
        self.snapshot: Snapshot | None = None

    def write(self, snapshot: Snapshot) -> None:
        self.snapshot = snapshot

    def read(self) -> Snapshot | None:
        return self.snapshot


@dataclass
class Coverage:
    cells: dict[int, set[Cell]] = field(default_factory=dict)  # by level
    screens: set[str] = field(default_factory=set)

    def add(self, other: "Coverage") -> None:
        for level, cells in other.cells.items():
            self.cells.setdefault(level, set()).update(cells)
        self.screens |= other.screens


def floor(level: int) -> set[Cell]:
    """The cells a robot can ever stand on."""
    walls, start = PARSED[level].walls, PARSED[level].start
    seen, queue = {start}, deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in MOVES.values():
            cell = (x + dx, y + dy)
            if cell not in walls and cell not in seen:
                seen.add(cell)
                queue.append(cell)
    return seen


def near_drones(game: Game) -> set[Cell]:
    """Where a drone is, and next to it."""
    steps = [(0, 0), *MOVES.values()]
    return {(drone.x + dx, drone.y + dy) for drone in game.drones for dx, dy in steps}


def towards(game: Game, wanted: set[Cell], avoid: set[Cell]) -> str | None:
    """The first move of a shortest way to any wanted cell."""
    queue = deque([(game.robot, "")])
    seen = {game.robot}
    while queue:
        (x, y), first = queue.popleft()
        for key, (dx, dy) in MOVES.items():
            cell = (x + dx, y + dy)
            if cell in game.level.walls or cell in avoid or cell in seen:
                continue
            if cell in wanted:
                return first or key
            seen.add(cell)
            queue.append((cell, first or key))
    return None


def _choose(rng: random.Random, game: Game, unvisited: set[Cell]) -> str:
    match game.screen:
        case Screen.MENU:
            key = rng.choice("UDEE")
            # Quitting ends the run: rare, so that runs are long.
            quits = key == "E" and MAIN_MENU[game.choice] == "QUIT"
            return "U" if quits and rng.random() < 0.95 else key
        case Screen.PAUSED:
            return rng.choice("UDEEP")
        case Screen.WON | Screen.LOST:
            return "E"
    roll = rng.random()
    if roll < 0.02:
        return "P"
    if roll < 0.35:
        return rng.choice("UDLR.")
    # Somewhere new first; with nothing new left, finish the level.
    goal = unvisited or set(game.batteries) or {game.level.exit}
    return towards(game, goal, near_drones(game)) or "."


def explore(rng: random.Random, seed: int, level: int | None, length: int) -> tuple[str, Coverage]:
    """A list of inputs for a game with this seed, and where the plan took the robot."""
    game = Game(seed, MemorySaves())
    if level is not None:
        game.start_level(level - 1)
    keys, covered = "", Coverage()
    while len(keys) < length and not game.quit:
        covered.screens.add(game.screen.value)
        unvisited: set[Cell] = set()
        if game.screen is Screen.PLAYING:
            visited = covered.cells.setdefault(game.number, set())
            visited.add(game.robot)
            unvisited = floor(game.number) - visited
        key = _choose(rng, game, unvisited)
        keys += key
        try:
            game.step(key)
        except Exception:  # the model is the game: its crash is where the inputs should end
            break
    return keys, covered
