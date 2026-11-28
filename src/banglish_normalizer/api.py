"""Core public API for banglish-normalizer."""

from __future__ import annotations

from typing import Literal

from .detect import detect as _detect
from .normalize import normalize as _normalize
from .query import normalize_query as _normalize_query
from .transliterate import transliterate as _transliterate
from .types import Detection


def detect(text: str) -> Detection:
    """Identify the language of ``text`` as a whole and per token.

    Returns one of ``"en"``, ``"bn"``, ``"banglish"`` or ``"mixed"`` for
    the whole text, plus a per-token breakdown. Heuristic only (script +
    lexicon); no model dependency.
    """
    return _detect(text)


def transliterate(text: str) -> str:
    """Transliterate Banglish (romanised Bengali) into Bangla script.

    Handles common spelling variants such as ``bhalo/valo``, ``kemon/kmn``
    and ``ki/ke``. Tokens that are not recognised as Banglish are passed
    through unchanged, so mixed input keeps its English words. Uses a
    curated word lexicon with a phonetic fallback for unseen words.
    """
    return _transliterate(text)


def normalize(
    text: str,
    *,
    digits_to: Literal["bn", "ascii", "keep"] = "bn",
) -> str:
    """Normalize Bangla text.

    Applies Unicode NFC, consistent ya-phala/hasanta/ZWJ handling, Bangla
    <-> ASCII digit conversion (direction controlled by ``digits_to``) and
    punctuation cleanup.
    """
    return _normalize(text, digits_to=digits_to)


def normalize_query(
    text: str,
    *,
    return_both: bool = False,
) -> str | tuple[str, str]:
    """Normalize a query for search / RAG.

    Lowercases, transliterates Banglish -> Bangla, normalizes digits,
    collapses whitespace. With ``return_both=True`` returns
    ``(bangla_form, latin_form)`` for hybrid retrieval.
    """
    return _normalize_query(text, return_both=return_both)
