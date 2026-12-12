"""Planted defects: one small change each to the game, and the tests that must fail.

A test that has never failed proves nothing. ``scripts/prove_defects.py`` plants each defect in
turn, runs the tests named for it, requires every one of them to fail, and puts the code back.
"""

from dataclasses import dataclass

GAME = "src/parcelbot/game.py"
RENDER = "src/parcelbot/render.py"
LEVELS = "src/parcelbot/levels.py"

RULES = "tests/test_rules.py::"
SMOKE = "tests/packaged/test_smoke.py::test_the_build_starts_a_game_and_quits"
REPLAY = "tests/packaged/test_replays.py::test_the_recorded_replay_finishes_the_level"
WHOLE = "tests/packaged/test_replays.py::test_the_recorded_replay_wins_the_whole_game"
SAVED = "tests/packaged/test_save_load.py::test_a_saved_game_continues_as_if_never_stopped"
BROKEN_SAVE = "tests/packaged/test_save_load.py::test_a_broken_save_is_refused_without_a_crash"
SCREEN = "tests/packaged/test_screens.py::test_the_screen_matches_its_approved_picture"
ON_SCREEN = "tests/packaged/test_on_screen.py::"
TOP_BAR = ON_SCREEN + "test_the_top_bar_counts_up_through_the_three_levels"
ACTORS = ON_SCREEN + "test_the_robot_and_the_drones_are_always_there"
BATTERIES = ON_SCREEN + "test_the_batteries_left_on_the_floor_match_the_top_bar"
EXIT = ON_SCREEN + "test_the_exit_looks_open_only_when_every_battery_is_in"
EXPLORE = "tests/packaged/test_exploration.py::test_a_short_exploration_finds_nothing"


@dataclass(frozen=True)
class Defect:
    id: str
    what: str
    file: str
    find: str  # must occur exactly once in ``file``
    replace: str
    caught_by: tuple[str, ...]  # pytest node ids that must fail


CATALOGUE = (
    Defect(
        "D01",
        "Walls are not solid",
        GAME,
        "if target not in self.level.walls:",
        "if True:",
        (f"{REPLAY}[3]", WHOLE),
    ),
    Defect(
        "D02",
        "Level 1 cannot be finished: the exit is walled in",
        LEVELS,
        "#....##...#....#\n#.B......B#...X#",
        "#....##...#...##\n#.B......B#..#X#",
        (f"{REPLAY}[1]", f"{SCREEN}[level1]"),
    ),
    Defect(
        "D03",
        "The exit opens before every battery is collected",
        GAME,
        "if self.robot == self.level.exit and not self.batteries:",
        "if self.robot == self.level.exit:",
        (RULES + "test_the_exit_is_shut_until_every_battery_is_collected",),
    ),
    Defect(
        "D04",
        "Touching a drone costs no life",
        GAME,
        "self.lives -= 1",
        "self.lives -= 0",
        (
            RULES + "test_walking_into_a_drone_costs_a_life_and_restarts_the_level",
            f"{SCREEN}[game-over]",
        ),
    ),
    Defect(
        "D05",
        "A drone that flies into the robot is not noticed",
        GAME,
        "            if self._caught():\n                return\n",
        "",
        (RULES + "test_a_drone_flying_into_the_robot_costs_a_life",),
    ),
    Defect(
        "D06",
        "The last life does not end the game",
        GAME,
        "if self.lives:",
        "if True:",
        (RULES + "test_the_last_life_ends_the_game", f"{SCREEN}[game-over]"),
    ),
    Defect(
        "D07",
        "Drones fly through the walls inside the room",
        GAME,
        "blocked = self.level.walls | {self.level.exit}",
        "blocked = {(x, y) for x, y in self.level.walls if x in (0, 15) or y in (0, 9)}",
        (RULES + "test_a_drone_turns_round_at_a_wall_inside_the_room", WHOLE),
    ),
    Defect(
        "D08",
        "The seed is ignored",
        GAME,
        'rng = random.Random(f"{self.seed}:{number}")',
        'rng = random.Random(f"{number}")',
        (RULES + "test_the_seed_decides_which_way_drones_set_off",),
    ),
    Defect(
        "D09",
        "QUIT does nothing",
        GAME,
        "self.quit = True",
        "pass",
        (SMOKE,),
    ),
    Defect(
        "D10",
        "Pausing crashes the game",
        GAME,
        "self._open(Screen.PAUSED)",
        "raise KeyError(key)",
        (SMOKE, f"{SCREEN}[paused]"),
    ),
    Defect(
        "D11",
        "SAVE says SAVED and writes nothing",
        GAME,
        "self.saves.write(snapshot)",
        "pass",
        (f"{SAVED}[40]",),
    ),
    Defect(
        "D12",
        "Loading forgets when the drones move next",
        GAME,
        "self.clock, self.robot, self.drones = saved.clock,",
        "self.clock, self.robot, self.drones = 0,",
        (f"{SAVED}[40]", f"{SAVED}[150]"),
    ),
    Defect(
        "D13",
        "Loading brings every battery back",
        GAME,
        "self.batteries = frozenset(saved.batteries)",
        "self.batteries = level.batteries",
        (f"{SAVED}[150]",),
    ),
    Defect(
        "D14",
        "A broken save crashes the game",
        GAME,
        'except SaveError as error:\n            self.message = "SAVE IS BROKEN"',
        'except KeyError as error:\n            self.message = "SAVE IS BROKEN"',
        (BROKEN_SAVE,),
    ),
    Defect(
        "D15",
        "Saving on level 2 crashes",
        GAME,
        "    def _save(self) -> None:\n",
        "    def _save(self) -> None:\n"
        "        if self.number == 1:\n            raise IndexError\n",
        (EXPLORE,),
    ),
    Defect(
        "D16",
        "The top bar is pushed off the right edge",
        RENDER,
        "text(surface, line, 6, x=8)",
        "text(surface, line, 6, x=200)",
        (TOP_BAR, f"{SCREEN}[level1]"),
    ),
    Defect(
        "D17",
        "The battery counter is one too high",
        RENDER,
        "{total - len(game.batteries)}",
        "{total - len(game.batteries) + 1}",
        (BATTERIES, f"{SCREEN}[level1]"),
    ),
    Defect(
        "D18",
        "The exit always looks open",
        RENDER,
        "colour = EXIT_SHUT if game.batteries else EXIT_OPEN",
        "colour = EXIT_OPEN",
        (EXIT, f"{SCREEN}[level1]"),
    ),
    Defect(
        "D19",
        "The robot is drawn 3 pixels off its cell",
        RENDER,
        "left, top = _cell(*game.robot)\n",
        "left, top = _cell(*game.robot)\n    left += 3\n",
        (ACTORS, f"{SCREEN}[level1]"),
    ),
    Defect(
        "D20",
        "Batteries are a slightly darker green",
        RENDER,
        "BATTERY = (80, 200, 120)",
        "BATTERY = (80, 190, 120)",
        (BATTERIES, f"{SCREEN}[level1]"),
    ),
    Defect(
        "D21",
        "The second menu entry is drawn where the third belongs",
        RENDER,
        "top + index * 40",
        "top + index * 40 + (40 if index == 1 else 0)",
        (f"{SCREEN}[menu]", f"{SCREEN}[paused]"),
    ),
)
