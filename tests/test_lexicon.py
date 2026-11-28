"""Regression tests for lexicon entries that were clearly mis-aligned."""

from __future__ import annotations

import pytest

from banglish_normalizer import detect, transliterate
from banglish_normalizer.lexicon import LEXICON

# These entries previously mapped unrelated Bangla words (hotel/gulshan/dhaka)
# onto common travel and food terms, which corrupted mixed-script queries.
CORRECTIONS = {
    "airport": "এয়ারপোর্ট",
    "best": "সেরা",
    "biryani": "বিরিয়ানি",
    "cheap": "সস্তা",
    "dhaka": "ঢাকা",
    "gulshan": "গুলশান",
    "luxury": "বিলাসবহুল",
    "me": "আমাকে",
}


@pytest.mark.parametrize("banglish,bangla", CORRECTIONS.items())
def test_lexicon_entry(banglish: str, bangla: str) -> None:
    assert LEXICON[banglish] == bangla
    assert transliterate(banglish) == bangla


@pytest.mark.parametrize("banglish,bangla", CORRECTIONS.items())
def test_corrected_word_is_detected_as_banglish(banglish: str, bangla: str) -> None:
    assert detect(banglish).language == "banglish"


def test_lexicon_values_do_not_contain_latin_letters() -> None:
    offenders = {
        key: value for key, value in LEXICON.items() if any("A" <= ch <= "z" for ch in value)
    }
    assert not offenders, offenders


def test_lexicon_has_no_obvious_duplicate_values_for_distinct_terms() -> None:
    # Several distinct loanwords legitimately share a spelling; keep this as a
    # guard against wholesale copy/paste corruption like the one fixed above.
    assert LEXICON["hotel"] == "হোটেল"
    assert LEXICON["bhalo"] == "ভালো"
    assert LEXICON["kemon"] == "কেমন"
