"""Plays the build with made-up inputs and reports what broke.

    uv run python scripts/explore.py                    # packages the game, then 20 runs
    uv run python scripts/explore.py --build <exe> --runs 200

Exit code 1 means defects were found. The report is `reports/defects/index.html`.
"""

import argparse
import logging
import random
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from bot import Coverage, floor
from bot import explore as make_inputs
from build import build as package
from defects import HANG, Defect, shrink, signature, up_to_the_crash, write_report
from driver import Build, Run

from parcelbot.game import PARSED

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "defects"
TIMEOUT = 60.0


def attempt(
    command: Sequence[str],
    keys: str,
    seed: int,
    level: int | None,
    frames: Path | None = None,
) -> Run:
    """One run of the build in an empty folder, so that no save is left over from before."""
    with tempfile.TemporaryDirectory() as folder:
        try:
            return Build(command, Path(folder)).run(
                keys, seed=seed, level=level, frames=frames, timeout=TIMEOUT
            )
        except subprocess.TimeoutExpired:
            return Run(-1, f"{HANG} {TIMEOUT:.0f} seconds")


def narrow(command: Sequence[str], defect: Defect, out: Path) -> None:
    """Shortens the reproduction and takes the picture from just before the defect."""

    def same(keys: str) -> bool:
        return signature(attempt(command, keys, defect.seed, defect.level)) == defect.signature

    # Every attempt at shortening a hang costs the whole timeout: it is reported as found.
    if defect.signature != "hang":
        defect.keys = shrink(up_to_the_crash(defect.keys, defect.log), same)
    defect.log = attempt(command, defect.keys, defect.seed, defect.level).log
    if len(defect.keys) > 1 and defect.signature != "hang":
        with tempfile.TemporaryDirectory() as folder:
            frames = Path(folder)
            attempt(command, defect.keys[:-1], defect.seed, defect.level, frames)
            pictures = sorted(frames.glob("*.png"))
            if pictures:
                (out / defect.id).mkdir(parents=True, exist_ok=True)
                shutil.copy(pictures[-1], out / defect.id / "before.png")


def run_exploration(
    command: Sequence[str], runs: int, length: int, seed: int, out: Path, note: str = ""
) -> list[Defect]:
    shutil.rmtree(out, ignore_errors=True)
    found: dict[str, Defect] = {}
    covered, inputs = Coverage(), 0
    for number in range(runs):
        rng = random.Random(f"{seed}:{number}")
        game_seed, level = rng.randrange(1000), rng.choice([None, 1, 2, 3])
        keys, coverage = make_inputs(rng, game_seed, level, length)
        covered.add(coverage)
        inputs += len(keys)
        run = attempt(command, keys, game_seed, level)
        what = signature(run)
        if what is None:
            continue
        if what in found:
            found[what].times += 1
        else:
            found[what] = Defect(what, keys, game_seed, level, run.log)
    for defect in found.values():
        narrow(command, defect, out)
    facts = [("Note", note)] if note else []
    facts += [("Runs", str(runs)), ("Inputs", str(inputs)), ("Bot seed", str(seed))]
    for index in range(len(PARSED)):
        cells = len(covered.cells.get(index, set()))
        facts.append((f"Level {index + 1} floor visited", f"{cells} of {len(floor(index))}"))
    facts.append(("Screens reached", ", ".join(sorted(covered.screens))))
    write_report(out, list(found.values()), facts)
    for key, value in facts:
        print(f"{key}: {value}")
    return list(found.values())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", help="the executable to test; packaged now if not given")
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--length", type=int, default=1500, help="inputs in one run")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)  # the bot's own copy of the game has nothing to say
    with tempfile.TemporaryDirectory() as work:
        executable = args.build or str(package(Path(work)))
        found = run_exploration([executable], args.runs, args.length, args.seed, OUT)
    for defect in found:
        print(f"DEFECT {defect.signature} ({defect.times} run(s), {len(defect.keys)} inputs)")
    print(f"report: {OUT / 'index.html'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
