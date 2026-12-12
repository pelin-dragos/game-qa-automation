"""Stage 1 spike: are the frames the same on this machine, on Linux and in a packaged build?

uv run python scripts/spike.py          # this machine, then the Linux container
uv run python scripts/spike.py --here   # this system only, printed as JSON
"""

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from build import build

ROOT = Path(__file__).resolve().parent.parent
MOVES = 600
SEED = 7


def system_font_hash() -> str:
    """The same text in pygame's bundled font, to see what our own font avoids."""
    import pygame

    pygame.font.init()
    surface = pygame.font.Font(None, 32).render("BATTERY 3/5", True, (255, 255, 255), (0, 0, 0))
    return hashlib.sha256(pygame.image.tobytes(surface, "RGB")).hexdigest()


def run(command: list[str], replay: Path) -> tuple[str, float, float]:
    """One headless run: the hash of its frames, its frame time and its total time."""
    started = time.perf_counter()
    result = subprocess.run(
        [*command, "--headless", "--seed", str(SEED), "--inputs", str(replay)],
        capture_output=True,
        text=True,
        timeout=300,
        check=True,
    )
    total = time.perf_counter() - started
    digest = re.search(r"frames sha256=(\w+)", result.stdout)
    seconds = re.search(r"seconds=([\d.]+)", result.stdout)
    if digest is None or seconds is None:
        raise RuntimeError(f"unexpected output: {result.stdout}")
    return digest.group(1), float(seconds.group(1)) / MOVES * 1000, total


def measure() -> dict[str, object]:
    moves = "E" + "".join(random.Random(SEED).choices("UDLR.", k=MOVES - 1))
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        replay = work / "replay.txt"
        replay.write_text(moves, encoding="utf-8")
        source = run([sys.executable, "-m", "parcelbot"], replay)
        started = time.perf_counter()
        executable = build(work)
        build_seconds = time.perf_counter() - started
        packaged = run([str(executable)], replay)
    return {
        "source": source[0],
        "build": packaged[0],
        "font": system_font_hash(),
        "ms_per_frame": round(source[1], 2),
        "run_seconds": round(source[2], 2),
        "build_run_seconds": round(packaged[2], 2),
        "build_seconds": round(build_seconds, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--here", action="store_true")
    if parser.parse_args().here:
        os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
        print(json.dumps(measure()))
        return 0

    host = measure()
    subprocess.run(["docker", "compose", "build", "--quiet"], cwd=ROOT, check=True)
    inside = subprocess.run(
        ["docker", "compose", "run", "--rm", "checks", "python", "scripts/spike.py", "--here"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    linux = json.loads(inside.stdout.strip().splitlines()[-1])

    print(f"{'':20}{sys.platform:>18}{'linux container':>18}")
    for key in host:
        print(f"{key:20}{str(host[key])[:16]:>18}{str(linux[key])[:16]:>18}")
    frames = {host["source"], host["build"], linux["source"], linux["build"]}
    print(f"\nframes identical in all four runs: {len(frames) == 1}")
    print(f"pygame's bundled font identical: {host['font'] == linux['font']}")
    return 0 if len(frames) == 1 else 1


if __name__ == "__main__":
    sys.exit(main())
