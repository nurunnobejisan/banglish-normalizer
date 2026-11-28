"""Public types for banglish-normalizer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Language = Literal["en", "bn", "banglish", "mixed"]
TokenLanguage = Literal["en", "bn", "banglish"]


@dataclass(frozen=True)
class TokenDetection:
    """Language of a single whitespace-delimited token."""

    token: str
    language: TokenLanguage


@dataclass(frozen=True)
class Detection:
    """Language detection result for a piece of text."""

    language: Language
    tokens: tuple[TokenDetection, ...] = field(default_factory=tuple)
