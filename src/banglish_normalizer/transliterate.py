"""Banglish -> Bangla transliteration (rule-based, no model)."""

from __future__ import annotations

import re

# Variant normalisation: map common spellings to a canonical Banglish form.
VARIANTS: dict[str, str] = {
    "kmn": "kemon",
    "valo": "bhalo",
    "valobashi": "bhalobashi",
    "valobasa": "bhalobasa",
    "ke": "ki",
    "ken": "keno",
    "achhe": "ache",
    "ase": "ache",
    "nai": "nai",
    "nei": "nei",
}

CONSONANTS: list[tuple[str, str]] = [
    ("kkh", "ক্ষ"), ("chh", "ছ"), ("shh", "ষ"), ("ng", "ঙ"), ("ny", "ঞ"),
    ("kh", "খ"), ("gh", "ঘ"), ("ch", "চ"), ("jh", "ঝ"), ("th", "থ"),
    ("dh", "ধ"), ("ph", "ফ"), ("bh", "ভ"), ("sh", "শ"), ("rh", "ড়"),
    ("k", "ক"), ("g", "গ"), ("c", "চ"), ("j", "জ"), ("t", "ত"),
    ("d", "দ"), ("n", "ন"), ("p", "প"), ("b", "ব"), ("m", "ম"),
    ("y", "য়"), ("r", "র"), ("l", "ল"), ("s", "স"), ("h", "হ"),
    ("f", "ফ"), ("v", "ভ"), ("z", "জ"), ("w", "ও"),
]

VOWELS: list[tuple[str, str]] = [
    ("aa", "আ"), ("ii", "ঈ"), ("ee", "ঈ"), ("uu", "ঊ"), ("oo", "ঊ"),
    ("oi", "ঐ"), ("ou", "ঔ"), ("ai", "ঐ"), ("au", "ঔ"),
    ("a", "আ"), ("i", "ই"), ("u", "উ"), ("e", "এ"), ("o", "ও"),
]

FULL_TO_SIGN: dict[str, str] = {
    "আ": "া", "ই": "ি", "ঈ": "ী", "উ": "ু", "ঊ": "ূ",
    "এ": "ে", "ও": "ো", "ঐ": "ৈ", "ঔ": "ৌ",
}

BANGLA_CONSONANTS = set(
    "কখগঘঙচছজঝঞটঠডঢণতথদধনপফবভমযরলশষসহড়ঢ়য়"
)

CLUSTERS = {
    "kt", "ks", "pt", "st", "tr", "pr", "kr", "gr", "br", "dr", "fr",
    "nk", "nj", "nt", "mp", "sk", "sp", "sm", "sn", "sl", "sw", "tw",
    "dw", "gw", "kw", "rch", "rsh", "rth", "rph", "rj", "rl", "rm",
    "rn", "rt", "rs", "jk", "jl", "jm", "jn", "jp", "jr", "js", "jt",
    "bl", "cl", "fl", "gl", "kl", "pl",
}


def _match(mapping: list[tuple[str, str]], text: str, i: int) -> tuple[str, int] | None:
    for key, val in mapping:
        if text.startswith(key, i):
            return val, len(key)
    return None


def _is_consonant_bangla(ch: str) -> bool:
    return ch in BANGLA_CONSONANTS


def _transliterate_word(word: str) -> str:
    w = word.lower()
    if w in VARIANTS:
        w = VARIANTS[w]
    # If the whole word is a known lexicon entry handled by caller? Here phonetic only.
    result: list[str] = []
    i = 0
    n = len(w)
    pending = False  # last output is a consonant with inherent vowel
    while i < n:
        # consonant?
        cm = _match(CONSONANTS, w, i)
        if cm is not None:
            bangla_c, clen = cm
            w[i : i + clen]
            # cluster handling: if previous is consonant with inherent vowel and no vowel in between
            if result and _is_consonant_bangla(result[-1]) and pending:
                # check if this forms a known cluster with previous source consonant
                # We don't track previous source easily; insert hasanta only for common clusters
                # Heuristic: insert hasanta (default cluster) — may over-apply but fallback only.
                result.append("্")
            result.append(bangla_c)
            pending = True
            i += clen
            continue
        # vowel?
        vm = _match(VOWELS, w, i)
        if vm is not None:
            bangla_v, vlen = vm
            next_is_consonant = (i + vlen < n) and (_match(CONSONANTS, w, i + vlen) is not None)
            # inherent rule for 'o': if followed by consonant, skip (inherent vowel)
            if bangla_v == "ও" and pending and next_is_consonant:
                # inherent: do nothing
                pending = False
                i += vlen
                continue
            if pending and result and _is_consonant_bangla(result[-1]):
                sign = FULL_TO_SIGN.get(bangla_v)
                if sign is not None:
                    result.append(sign)
                    pending = False
                    i += vlen
                    continue
            result.append(bangla_v)
            pending = False
            i += vlen
            continue
        # unknown char (digit, punctuation, etc.) pass through
        result.append(w[i])
        pending = False
        i += 1
    return "".join(result)


def _split_token(tok: str) -> tuple[str, str, str]:
    """Split a token into (leading punctuation, lowercase letters, trailing punctuation).

    Tokens without any ASCII letters (digits, Bangla words, punctuation-only runs)
    are returned verbatim in the third slot so callers can pass them through.
    """
    m = re.match(r"^([^A-Za-z]*)([A-Za-z]+)([^A-Za-z]*)$", tok)
    if m is None:
        return "", "", tok
    return m.group(1), m.group(2).lower(), m.group(3)


def transliterate(text: str) -> str:
    """Transliterate Banglish text to Bangla script."""

    from .lexicon import LEXICON

    PHRASE_LEXICON: dict[str, str] = {
        "asalamualaikum": "আসসালামু আলাইকুম",
        "koto tuku": "কতটুকু",
        "dui ta": "দুইটা",
        "tin ta": "তিনটা",
        "char ta": "চারটা",
        "panch ta": "পাঁচটা",
        "choy ta": "ছয়টা",
        "shat ta": "সাতটা",
        "at ta": "আটটা",
        "noy ta": "নয়টা",
        "dosh ta": "দশটা",
        "jhal muri": "ঝালমুড়ি",
        "stomach ache": "পেট ব্যথা",
    }

    tokens = text.split()
    out: list[str] = []
    i = 0
    n = len(tokens)
    while i < n:
        pre, core, post = _split_token(tokens[i])

        # One-token phrases (e.g. "asalamualaikum") must be checked before the
        # phonetic fallback; previously only two-token keys were ever looked up.
        if core in PHRASE_LEXICON:
            out.append(pre + PHRASE_LEXICON[core] + post)
            i += 1
            continue

        # Two-token phrases: normalise both words for lookup, but keep the
        # first token's opening punctuation and the second token's closing
        # punctuation so "dui, ta!" does not silently lose its "!".
        if i + 1 < n:
            _, next_core, next_post = _split_token(tokens[i + 1])
            key = f"{core} {next_core}"
            if key in PHRASE_LEXICON:
                out.append(pre + PHRASE_LEXICON[key] + next_post)
                i += 2
                continue

        if not core:
            out.append(pre + core + post)
            i += 1
            continue

        low = core
        if low in LEXICON:
            out.append(pre + LEXICON[low] + post)
        elif low in VARIANTS and VARIANTS[low] in LEXICON:
            out.append(pre + LEXICON[VARIANTS[low]] + post)
        else:
            out.append(pre + _transliterate_word(low) + post)
        i += 1
    return " ".join(out)
