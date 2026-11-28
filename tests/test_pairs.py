"""Tests for the Banglish -> Bangla pair dataset."""

from __future__ import annotations

import csv
from pathlib import Path

DATA = Path(__file__).parent / "data" / "banglish_pairs.tsv"


def _rows() -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    with DATA.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader)
        assert header == ["banglish", "bangla"], header
        for row in reader:
            if not row:
                continue
            assert len(row) == 2, row
            rows.append((row[0], row[1]))
    return rows


def test_pairs_file_exists_and_has_50_plus() -> None:
    rows = _rows()
    assert len(rows) >= 50, len(rows)


def test_pairs_nonempty() -> None:
    for banglish, bangla in _rows():
        assert banglish.strip()
        assert bangla.strip()


# Accuracy test is wired up once transliterate() is implemented (Phase 1).
# def test_transliteration_accuracy():
#     from banglish_normalizer import transliterate
#     rows = _rows()
#     correct = sum(transliterate(b) == bn for b, bn in rows)
#     assert correct / len(rows) >= 0.8
