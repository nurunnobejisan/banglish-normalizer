# Changelog

## [0.1.0] - 2026-11-28

### Added
- Implementations of `detect`, `transliterate`, `normalize`, `normalize_query`.
- 640 Banglish -> Bangla test pairs in `tests/data/banglish_pairs.tsv`.
- Word-level lexicon + phonetic fallback + phrase contractions.
- CLI entry point `banglish`.
- GitHub Actions CI (Python 3.10-3.13) and trusted PyPI publishing workflow.
- Type hints, `py.typed`, issue templates.

### Measured
- Transliteration accuracy on bundled pairs: 639/640 = 99.8%.
