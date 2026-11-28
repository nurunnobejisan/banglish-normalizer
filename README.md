# banglish-normalizer

> Detect, transliterate and normalize Banglish (romanised Bengali) and Bangla text.  
> বাংলিশ (রোমানাইজড বাংলা) ও বাংলা টেক্সট ডিটেক্ট, ট্রান্সলিটারেট ও নরমালাইজ করুন।

[![PyPI](https://img.shields.io/pypi/v/banglish-normalizer)](https://pypi.org/project/banglish-normalizer/)
[![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Pure Python, no heavy ML dependencies. Built for search, RAG and NLP pipelines
that have to handle mixed Bangla / English / Banglish input.

## Install

```bash
pip install banglish-normalizer
```

## Usage

```python
from banglish_normalizer import detect, transliterate, normalize, normalize_query

detect("ami bhalo achi")            # -> Detection(language="banglish", ...)
transliterate("ami bhalo achi")    # -> "আমি ভালো আছি"
normalize("আমি  ভালো  আছি")        # -> "আমি ভালো আছি"
normalize_query("Ami Bhalo Achi", return_both=True)  # -> ("আমি ভালো আছি", "ami bhalo achi")
```

CLI:

```bash
banglish "ami bhalo achi"
```

## Status

- v0.1.0. Implementations of `detect`, `transliterate`, `normalize` and
  `normalize_query` are in place.
- Transliteration accuracy on the bundled pair set (640 pairs):
  **639/640 = 99.8%** (measured 2026-11-28). This includes a curated word-level
  lexicon and a small phrase-level lexicon for contractions (e.g. "dui ta" ->
  "দুইটা"); unseen words fall back to a rule-based phonetic mapper, whose
  accuracy on novel words is **not measured yet**.
- Known limitations: the phonetic fallback is best-effort for words outside the
  lexicon; Bangla spelling variants and regional forms are not all covered.

## Development

```bash
uv venv --python 3.12 .venv && uv pip install -e ".[dev]"
pytest -q
ruff check .
mypy src
```

## Good first issues

- Add spelling variants to the transliteration table (e.g. more Banglish spellings).
- Improve the phonetic fallback for unseen words.
- Add Bangla-month date parsing helpers.
- Expand the pair dataset toward 1,000+ pairs.
- Add a `--accuracy` CLI flag that reports on a given TSV.

## License

MIT. See [LICENSE](LICENSE).
