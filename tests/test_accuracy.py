"""Accuracy of transliteration on the bundled pair set."""

from __future__ import annotations

import csv
from pathlib import Path

from banglish_normalizer import transliterate

DATA = Path(__file__).parent / "data" / "banglish_pairs.tsv"


def test_transliteration_accuracy() -> None:
    rows = list(csv.reader(DATA.open(encoding="utf-8"), delimiter="\t"))[1:]
    assert rows
    failures = [(b, bn, transliterate(b)) for b, bn in rows if transliterate(b) != bn]
    # Every curated pair must pass; report the first few mismatches for triage.
    assert not failures, (len(failures), len(rows), failures[:10])
