"""From a failed run to one defect: what it is, the shortest inputs that show it, and a report."""

import hashlib
import re
from collections.abc import Callable
from dataclasses import dataclass
from html import escape
from pathlib import Path

from driver import Run

HANG = "no answer within"
FRAME = re.compile(r'File "[^"]*?([\w]+\.py)", line \d+, in (\S+)')


def signature(run: Run) -> str | None:
    """What went wrong, without what differs from run to run. None: nothing did.

    Line numbers are left out, so that the same defect keeps its name in the next build.
    """
    if run.log.startswith(HANG):
        return "hang"
    if "Traceback" in run.log:
        trace = run.log[run.log.index("Traceback") :]
        where = FRAME.findall(trace)
        error = re.search(r"^([A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt))\b", trace, re.M)
        name = error.group(1) if error else "unknown error"
        return f"{name} in {where[-1][0]}:{where[-1][1]}" if where else name
    refused = re.search(r"^WARNING (save failed|load failed): (.*)$", run.log, re.M)
    if refused:
        # The run starts with no save, so a save the game refuses is one it wrote itself.
        return f"{refused.group(1)}: {re.sub(r'[0-9]+', 'N', refused.group(2))}"
    return f"exit code {run.code}" if run.code != 0 else None


def up_to_the_crash(keys: str, log: str) -> str:
    """Drops the inputs after the frame the build says it crashed on."""
    crashed = re.search(r"^ERROR crash seed=\d+ frame=(\d+)", log, re.M)
    return keys[: int(crashed.group(1))] if crashed and int(crashed.group(1)) else keys


def shrink(keys: str, fails: Callable[[str], bool], budget: int = 200) -> str:
    """Takes out ever smaller pieces for as long as the same thing still goes wrong."""
    size = len(keys) // 2
    while size and budget:
        start = 0
        while start < len(keys) and budget:
            shorter = keys[:start] + keys[start + size :]
            if shorter:
                budget -= 1
            if shorter and fails(shorter):
                keys = shorter
            else:
                start += size
        size //= 2
    return keys


@dataclass
class Defect:
    signature: str
    keys: str
    seed: int
    level: int | None
    log: str
    times: int = 1

    @property
    def id(self) -> str:
        return hashlib.sha256(self.signature.encode()).hexdigest()[:10]

    @property
    def command(self) -> str:
        level = f" --level {self.level}" if self.level else ""
        return f"parcelbot --headless --seed {self.seed}{level} --inputs replay.txt"


STYLE = """
body { font: 16px/1.5 system-ui, sans-serif; margin: 2rem auto; max-width: 60rem; padding: 0 1rem; }
table { border-collapse: collapse; } th, td { border: 1px solid #888; padding: .3rem .6rem; }
pre { overflow-x: auto; border: 1px solid #888; padding: .6rem; }
img { max-width: 100%; }
@media (prefers-color-scheme: dark) { body { background: #111; color: #eee; } }
"""


def _section(defect: Defect, folder: Path) -> str:
    picture = ""
    if (folder / defect.id / "before.png").exists():
        picture = (
            f'<p><img src="{defect.id}/before.png" '
            'alt="The screen one input before the defect"></p>'
        )
    return f"""<section>
<h2>{escape(defect.signature)}</h2>
<p>Seen in {defect.times} run(s). Shortest inputs found: {len(defect.keys)}
(<a href="{defect.id}/replay.txt">replay.txt</a>).</p>
<p>To reproduce: <code>{escape(defect.command)}</code></p>
{picture}<pre>{escape(defect.log.strip())}</pre>
</section>"""


def write_report(folder: Path, defects: list[Defect], facts: list[tuple[str, str]]) -> Path:
    for defect in defects:
        (folder / defect.id).mkdir(parents=True, exist_ok=True)
        (folder / defect.id / "replay.txt").write_text(defect.keys + "\n", encoding="utf-8")
    rows = "".join(
        f'<tr><th scope="row">{escape(k)}</th><td>{escape(v)}</td></tr>' for k, v in facts
    )
    sections = "".join(_section(defect, folder) for defect in defects)
    found = f"{len(defects)} defect(s)" if defects else "No defect found"
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Exploration: {found}</title>
<style>{STYLE}</style>
</head>
<body>
<main>
<h1>{found}</h1>
<table><caption>The exploration that looked</caption>{rows}</table>
{sections}
</main>
</body>
</html>
"""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(page, encoding="utf-8")
    return folder / "index.html"
