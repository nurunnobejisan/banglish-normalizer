# banglish-normalizer

<div align="center">

> Detect, transliterate and normalize Banglish (romanised Bengali) and Bangla text.  
> বাংলিশ (রোমানাইজড বাংলা) ও বাংলা টেক্সট ডিটেক্ট, ট্রান্সলিটারেট ও নরমালাইজ করুন।

[![PyPI](https://img.shields.io/pypi/v/banglish-normalizer?style=flat-square)](https://pypi.org/project/banglish-normalizer/)
[![CI](https://img.shields.io/github/actions/workflow/status/nurunnobejisan/banglish-normalizer/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white)](https://github.com/nurunnobejisan/banglish-normalizer/actions/workflows/ci.yml)
[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](LICENSE)
[![Stars](https://img.shields.io/github/stars/nurunnobejisan/banglish-normalizer?style=flat-square&logo=github)](https://github.com/nurunnobejisan/banglish-normalizer/stargazers)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-7c3aed?style=flat-square)](CONTRIBUTING.md)

</div>

Pure Python, no heavy ML dependencies. Built for search, RAG and NLP pipelines
that have to handle mixed Bangla / English / Banglish input.

**[Contributing](CONTRIBUTING.md)** · **[Report an issue](https://github.com/nurunnobejisan/banglish-normalizer/issues/new/choose)**

## Install

```bash
pip install banglish-normalizer
```

From source:

```bash
git clone https://github.com/nurunnobejisan/banglish-normalizer.git
cd banglish-normalizer
uv venv --python 3.12 .venv && uv pip install -e ".[dev]"
```

## Usage

```python
from banglish_normalizer import detect, normalize, normalize_query, transliterate

detect("ami bhalo achi")            # -> Detection(language="banglish", ...)
transliterate("ami bhalo achi")    # -> "আমি ভালো আছি"
normalize("আমি  ভালো  আছি")        # -> "আমি ভালো আছি"
normalize("অর্ডার ১২৩", digits_to="ascii")  # -> "অর্ডার 123"
normalize_query("Ami Bhalo Achi", return_both=True)  # -> ("আমি ভালো আছি", "ami bhalo achi")
```

### Public API

| Function | Returns | Notes |
| --- | --- | --- |
| `detect(text)` | `Detection` | Whole-text label (`en`, `bn`, `banglish`, `mixed`) plus per-token labels |
| `transliterate(text)` | `str` | Lexicon first, phrase lexicon, then rule-based phonetic fallback |
| `normalize(text, digits_to="bn")` | `str` | NFC, ZWJ/ZWSP cleanup, digit conversion, whitespace cleanup |
| `normalize_query(text, return_both=False)` | `str \| tuple[str, str]` | Hybrid retrieval forms: Bangla only, or Bangla + Latin |

`detect()` classifies the word inside each token, ignoring surrounding
punctuation: `detect("kemon?")` is `banglish`, and the reported token text is
unchanged.

`digits_to` accepts `"bn"`, `"ascii"` or `"keep"`; any other value raises `ValueError`.

### CLI

```bash
banglish "ami bhalo achi"                    # default: transliterate + normalize
banglish --detect "ami bhalo achi"           # banglish
banglish --transliterate "kemon achhen"      # কেমন আছেন
banglish --normalize --digits ascii "১২৩"    # 123
banglish --query --both "KI KMN"             # two lines: Bangla, then Latin
printf 'kemon achi\nbhalo\n' | banglish --stdin   # one output line per input line
banglish --version
```

## Architecture

```text
api.py ── detect ─────> detect.py  (script check + lexicon/English heuristics)
      ├─ transliterate > transliterate.py (variant → phrase → word lexicon → phonetics)
      ├─ normalize ────> normalize.py (unicodedata NFC + ZWJ/digit/space rules)
      └─ normalize_query > query.py (latin lowercase → transliterate → normalize)
types.py holds frozen Detection / TokenDetection dataclasses.
cli.py is a thin argparse wrapper with a shared _render() dispatch.
```

The package has no runtime dependencies. `tests/data/banglish_pairs.tsv` is the
accuracy corpus; CI runs pytest, ruff and mypy on Python 3.10–3.13.

## Status

- v0.1.0. Implementations of `detect`, `transliterate`, `normalize` and
  `normalize_query` are in place.
- Transliteration accuracy on the bundled pair set (640 pairs):
  **640/640 = 100%** (measured 2026-11-28). This includes a curated word-level
  lexicon and a phrase-level lexicon for contractions (e.g. "dui ta" ->
  "দুইটা") and whole-word phrases (e.g. "asalamualaikum" ->
  "আসসালামু আলাইকুম"), with surrounding punctuation preserved. Unseen words
  fall back to a rule-based phonetic mapper, whose accuracy on novel words is
  **not measured yet**.
- Known limitations: the phonetic fallback is best-effort for words outside the
  lexicon; Bangla spelling variants and regional forms are not all covered.

## Development

```bash
uv venv --python 3.12 .venv && uv pip install -e ".[dev]"
pytest -q
ruff check .
mypy src
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Good first issues

- Add spelling variants to the transliteration table (e.g. more Banglish spellings).
- Improve the phonetic fallback for unseen words.
- Add Bangla-month date parsing helpers.
- Expand the pair dataset toward 1,000+ pairs.

## License

MIT. See [LICENSE](LICENSE).
