# Contributing

Thanks for your interest. This is early-stage work.

## Dev setup

```bash
uv venv --python 3.12 .venv && uv pip install -e ".[dev]"
pytest -q && ruff check . && mypy src
```

## Ground rules

- No invented metrics: anything not measured is reported as "not measured".
- Tests must not hit the live network; use recorded fixtures.
- Small conventional commits (`feat:`, `fix:`, `docs:`, ...).
- Keep the public API (`detect`, `transliterate`, `normalize`, `normalize_query`) stable.

## Good first issues

- Add spelling variants to the transliteration table.
- Add Bangla-month date parsing helpers.
- Expand the pair dataset toward 200+ pairs.
