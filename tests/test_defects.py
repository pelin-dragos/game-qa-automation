from pathlib import Path

from defects import HANG, Defect, shrink, signature, up_to_the_crash, write_report
from driver import Run

TRACE = """ERROR crash seed=5 frame=12
Traceback (most recent call last):
  File "parcelbot\\__main__.py", line 130, in main
  File "parcelbot\\game.py", line {line}, in _paused
KeyError: 'item {item}'
"""


def crash(line: int = 10, item: int = 1) -> Run:
    return Run(70, TRACE.format(line=line, item=item))


def test_the_same_crash_has_one_name_whatever_the_line_and_the_values() -> None:
    assert signature(crash()) == "KeyError in game.py:_paused"
    assert signature(crash(line=99, item=7)) == signature(crash())


def test_a_clean_run_is_no_defect() -> None:
    assert signature(Run(0, "INFO end screen=menu\n")) is None


def test_a_refused_save_and_a_silent_death_are_defects() -> None:
    log = "WARNING load failed: expected 4 whole numbers\n"
    assert signature(Run(0, log)) == "load failed: expected N whole numbers"
    assert signature(Run(3, "")) == "exit code 3"


def test_a_build_that_stops_answering_is_a_hang() -> None:
    assert signature(Run(-1, f"{HANG} 60 seconds")) == "hang"


def test_inputs_after_the_crash_are_dropped() -> None:
    assert up_to_the_crash("ERRRRR", "ERROR crash seed=5 frame=3\n") == "ERR"
    assert up_to_the_crash("ERR", "Killed") == "ERR"


def test_shrinking_keeps_only_what_is_needed() -> None:
    def fails(keys: str) -> bool:
        return "P" in keys and keys.index("P") < keys.rfind("E")

    assert shrink("UUUUPDDDDLLLLERRR", fails) == "PE"


def test_shrinking_stops_at_its_budget() -> None:
    tried = []

    def fails(keys: str) -> bool:
        tried.append(keys)
        return True

    shrink("U" * 1000, fails, budget=5)
    assert len(tried) == 5


def test_the_report_holds_the_replay_and_cannot_be_injected(tmp_path: Path) -> None:
    defect = Defect("<script>alert(1)</script>", "EPE", seed=5, level=2, log="<b>log</b>", times=3)
    page = write_report(tmp_path, [defect], [("Runs", "20")]).read_text(encoding="utf-8")
    assert "<script>" not in page
    assert "&lt;b&gt;log" in page
    assert "Seen in 3 run(s)" in page
    assert "--seed 5 --level 2 --inputs replay.txt" in page
    assert (tmp_path / defect.id / "replay.txt").read_text(encoding="utf-8") == "EPE\n"


def test_a_report_without_defects_says_so(tmp_path: Path) -> None:
    page = write_report(tmp_path, [], []).read_text(encoding="utf-8")
    assert "No defect found" in page
