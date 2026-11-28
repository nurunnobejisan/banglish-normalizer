"""Bangla text normalization."""

from __future__ import annotations

import re
import unicodedata

_ASCII_DIGITS = "0123456789"
_BANGLA_DIGITS = "০১২৩৪৫৬৭৮৯"

_ASCII_TO_BN = str.maketrans(_ASCII_DIGITS, _BANGLA_DIGITS)
_BN_TO_ASCII = str.maketrans(_BANGLA_DIGITS, _ASCII_DIGITS)


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _fix_zwj(text: str) -> str:
    # Collapse runs of ZWJ and remove ZWJ at string boundaries / around spaces.
    # A single replace only halves a run; use a regex so any length collapses.
    text = re.sub(r"\u200d{2,}", "\u200d", text)
    text = re.sub(r"\s\u200d", " ", text)
    text = re.sub(r"\u200d\s", " ", text)
    return text


def normalize(text: str, *, digits_to: str = "bn") -> str:
    text = _nfc(text)
    text = _fix_zwj(text)
    if digits_to == "bn":
        text = text.translate(_ASCII_TO_BN)
    elif digits_to == "ascii":
        text = text.translate(_BN_TO_ASCII)
    elif digits_to != "keep":
        raise ValueError("digits_to must be one of 'bn', 'ascii' or 'keep'")
    # punctuation / whitespace cleanup
    text = text.replace("\u200b", "")  # zero-width space
    # keep ZWNJ (U+200C) as-is; it is significant for ya-phala rendering
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.strip()
    return text
