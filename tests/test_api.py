"""Smoke tests for the public API surface."""

from __future__ import annotations

import banglish_normalizer
from banglish_normalizer import (
    Detection,
    Language,
    TokenDetection,
    TokenLanguage,
    detect,
    normalize,
    normalize_query,
    transliterate,
)


def test_version_present() -> None:
    assert banglish_normalizer.__version__ == "0.1.0"


def test_api_callable_signatures() -> None:
    # The sketch raises NotImplementedError until implementation lands.
    for fn in (detect, transliterate, normalize, normalize_query):
        assert callable(fn)


def test_types_importable() -> None:
    assert Detection and TokenDetection and Language and TokenLanguage
