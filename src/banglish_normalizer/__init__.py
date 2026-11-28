"""banglish-normalizer: detect, transliterate and normalize Banglish/Bangla text."""

from .api import detect, normalize, normalize_query, transliterate
from .types import Detection, Language, TokenDetection, TokenLanguage

__all__ = [
    "Detection",
    "Language",
    "TokenDetection",
    "TokenLanguage",
    "__version__",
    "detect",
    "normalize",
    "normalize_query",
    "transliterate",
]

__version__ = "0.1.0"
