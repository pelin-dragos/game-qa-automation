"""Drives a build of the game from outside, as a tester would: files in, log and frames out."""

import re
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Run:
    code: int
    log: str

    def value(self, pattern: str) -> str:
        """The first group of the pattern in the log; an absent line is a failed run."""
        found = re.search(pattern, self.log, re.MULTILINE)
        if found is None:
            raise AssertionError(f"the log has no {pattern!r}:\n{self.log}")
        return found.group(1)

    @property
    def end(self) -> str:
        return self.value(r"^INFO end (.*)$")

    @property
    def last_frame(self) -> str:
        return self.value(r"^INFO last sha256=(\w+)$")


@dataclass(frozen=True)
class Build:
    command: Sequence[str]
    folder: Path  # where this run's replay and save files go

    def run(
        self,
        keys: str,
        *,
        seed: int = 1,
        level: int | None = None,
        frames: Path | None = None,
        timeout: float = 120,
    ) -> Run:
        replay = self.folder / "replay.txt"
        replay.write_text(keys, encoding="utf-8")
        command = [*self.command, "--headless", "--seed", str(seed), "--inputs", str(replay)]
        command += ["--save", str(self.folder / "save.json")]
        if level is not None:
            command += ["--level", str(level)]
        if frames is not None:
            command += ["--frames", str(frames)]
        done = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        return Run(done.returncode, done.stdout + done.stderr)
