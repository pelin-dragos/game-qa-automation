"""The catalogue stays true as the code changes: a stale entry would prove nothing."""

from pathlib import Path

import pytest

from planted.catalogue import CATALOGUE, Defect

ROOT = Path(__file__).resolve().parent.parent


def test_ids_are_unique() -> None:
    assert len({defect.id for defect in CATALOGUE}) == len(CATALOGUE)


@pytest.mark.parametrize("defect", CATALOGUE, ids=lambda defect: defect.id)
def test_each_change_applies_to_exactly_one_place(defect: Defect) -> None:
    code = (ROOT / defect.file).read_text(encoding="utf-8")
    assert code.count(defect.find) == 1
    assert defect.replace != defect.find
    assert defect.caught_by
