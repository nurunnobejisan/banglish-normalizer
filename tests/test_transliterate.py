"""Tests for the transliteration layer: phrase table, variants, and phonetic fallback.

``transliterate`` is the only public entry point, but it has three very different
paths behind it — a two-token phrase table, the 600-entry word lexicon, and a
rule-based phonetic fallback. The fallback especially is easy to break silently
(hasanta insertion, inherent-vowel elision, punctuation passthrough), so each
behaviour is pinned here.
"""

from __future__ import annotations

import pytest

from banglish_normalizer.transliterate import (
    VARIANTS,
    _split_token,
    _transliterate_word,
    transliterate,
)

# --- phrase table -----------------------------------------------------------

PHRASE_CASES = [
    ("jhal muri", "ঝালমুড়ি"),
    ("stomach ache", "পেট ব্যথা"),
    ("panch ta", "পাঁচটা"),
    ("koto tuku", "কতটুকু"),
]


@pytest.mark.parametrize(("source", "expected"), PHRASE_CASES)
def test_phrase_table(source: str, expected: str) -> None:
    assert transliterate(source) == expected


def test_single_token_phrase_beats_phonetic_fallback() -> None:
    # Regression: one-token phrases used to be skipped, so this came out as
    # letter-by-letter phonetics instead of the phrase.
    assert transliterate("asalamualaikum") == "আসসালামু আলাইকুম"


def test_pair_punctuation_is_preserved_from_both_edges() -> None:
    assert transliterate("dui, ta!") == "দুইটা!"


def test_pair_that_is_not_in_the_table_still_transliterates() -> None:
    assert transliterate("dui kotha") == "দুই কথা"


# --- lexicon and variants ---------------------------------------------------


def test_word_lexicon_entry_wins_over_phonetics() -> None:
    assert transliterate("ache") == "আছে"


def test_variant_spelling_resolves_through_the_lexicon() -> None:
    # "kmn" has no lexicon entry of its own; it is only a variant of "kemon".
    assert "kmn" in VARIANTS
    assert transliterate("kmn") == "কেমন"


def test_phonetic_fallback_also_applies_the_variant_table() -> None:
    assert _transliterate_word("kmn") == "কেমন"


def test_punctuation_around_a_lexicon_word_survives() -> None:
    assert transliterate("kemon, acho?") == "কেমন, আছো?"


def test_uppercase_input_is_lowercased() -> None:
    assert transliterate("Dhaka") == "ঢাকা"
    assert transliterate("Bangla") == "বাংলা"


# --- passthrough ------------------------------------------------------------


@pytest.mark.parametrize("token", ["123", "বাংলা", "!!!", "৪৫"])
def test_tokens_without_ascii_letters_pass_through(token: str) -> None:
    assert transliterate(token) == token


def test_punctuation_only_token_in_a_phrase() -> None:
    assert transliterate("a - b") == "আ - ব"


def test_whitespace_is_collapsed() -> None:
    assert transliterate("ami   tomake  valobashi") == "আমি তোমাকে ভালোবাসি"
    assert transliterate("") == ""
    assert transliterate("   ") == ""


# --- phonetic fallback ------------------------------------------------------


def test_hasanta_is_inserted_for_a_consonant_cluster() -> None:
    # "school" is in no lexicon, so this exercises the cluster branch.
    assert transliterate("school") == "স্চূল"


def test_vowel_sign_is_used_after_a_consonant() -> None:
    assert _transliterate_word("korbo") == "কর্বো"


def test_inherent_o_before_a_consonant_emits_no_sign() -> None:
    assert _transliterate_word("kol") == "কল"


def test_non_letter_character_inside_a_word_passes_through() -> None:
    # The phonetic loop never assumes ASCII letters only.
    assert _transliterate_word("k1") == "ক1"


# --- token splitting --------------------------------------------------------


@pytest.mark.parametrize(
    ("token", "expected"),
    [
        ("(kemon)", ("(", "kemon", ")")),
        ("Bangla!", ("", "bangla", "!")),
        ("kemon123", ("", "kemon", "123")),
        ("৪৫", ("", "", "৪৫")),
        ("123", ("", "", "123")),
    ],
)
def test_split_token(token: str, expected: tuple[str, str, str]) -> None:
    assert _split_token(token) == expected
