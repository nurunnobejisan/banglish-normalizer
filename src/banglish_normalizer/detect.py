"""Language detection for Banglish/Bangla/English text."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from .types import Detection

from .lexicon import LEXICON

_BANGLA_RE = re.compile(r"[\u0980-\u09FF]")
_LATIN_RE = re.compile(r"[A-Za-z]")

_ENGLISH_WORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "shall",
    "should", "may", "might", "can", "could", "must", "need", "dare",
    "and", "or", "but", "if", "then", "else", "when", "where", "why",
    "how", "what", "which", "who", "whom", "whose", "this", "that",
    "these", "those", "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "her", "us", "them", "my", "your", "his", "its", "our",
    "their", "mine", "yours", "hers", "ours", "theirs", "in", "on", "at",
    "to", "for", "of", "with", "by", "from", "up", "about", "into",
    "through", "during", "before", "after", "above", "below", "between",
    "out", "off", "over", "under", "again", "further", "once", "here",
    "there", "all", "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than",
    "too", "very", "just", "now", "best", "hotel", "near", "search", "find", "show", "list", "get", "buy", "sell", "price",
}

_BANGLISH_HINTS = re.compile(
    r"(kh|gh|bh|sh|ch|dh|th|ph|aa|ee|oo|oi|ou|ai|au|chi|cho|che|na|no|bo|pa|ta)$",
    re.IGNORECASE,
)


def _token_language(tok: str) -> Literal["en", "bn", "banglish"]:
    # Classify the word itself, not the sentence punctuation attached to it.
    # "kemon?" and "achi." are Banglish; "!!!" stays English (no letters).
    core = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
    has_bn = bool(_BANGLA_RE.search(core))
    has_la = bool(_LATIN_RE.search(core))
    if has_bn and not has_la:
        return "bn"
    if has_la and not has_bn:
        low = core.lower()
        if low in LEXICON:
            return "banglish"
        if low in _ENGLISH_WORDS:
            return "en"
        from .transliterate import VARIANTS

        if low in VARIANTS:
            return "banglish"
        if _BANGLISH_HINTS.search(low):
            return "banglish"
        return "en"
    if has_bn and has_la:
        return "banglish"
    return "en"


def detect(text: str) -> Detection:
    from .types import Detection, TokenDetection

    tokens = text.split()
    toks = [TokenDetection(token=t, language=_token_language(t)) for t in tokens]
    langs = {t.language for t in toks}
    if not toks:
        overall: Literal["en", "bn", "banglish", "mixed"] = "en"
    elif langs == {"bn"}:
        overall = "bn"
    elif langs == {"en"}:
        overall = "en"
    elif langs == {"banglish"}:
        overall = "banglish"
    else:
        overall = "mixed"
    return Detection(language=overall, tokens=tuple(toks))
