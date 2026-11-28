"""Query normalization for search / RAG."""

from __future__ import annotations

import re

from .normalize import normalize
from .transliterate import transliterate


def normalize_query(text: str, *, return_both: bool = False) -> str | tuple[str, str]:
    latin = text.lower()
    latin = re.sub(r"\s+", " ", latin).strip()
    bangla = transliterate(latin)
    bangla = normalize(bangla, digits_to="bn")
    bangla = bangla.lower()
    latin_norm = normalize(latin, digits_to="ascii")
    if return_both:
        return (bangla, latin_norm)
    return bangla
