"""Accuracy of transliteration on the bundled pair set."""

from __future__ import annotations

import csv
from pathlib import Path

from banglish_normalizer import transliterate

DATA = Path(__file__).parent / "data" / "banglish_pairs.tsv"


def test_transliteration_accuracy() -> None:
    rows = list(csv.reader(DATA.open(encoding="utf-8"), delimiter="\t"))[1:]
    assert rows
    correct = sum(transliterate(b) == bn for b, bn in rows)
    accuracy = correct / len(rows)
    # Reported in README; keep a modest floor so CI stays meaningful.
    assert accuracy >= 0.9, (correct, len(rows), accuracy)
