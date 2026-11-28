"""Command-line interface for banglish-normalizer."""

from __future__ import annotations

import argparse
import sys

from .api import detect, normalize, normalize_query, transliterate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="banglish",
        description="Detect, transliterate and normalize Banglish/Bangla text.",
    )
    parser.add_argument("text", nargs="?", help="Input text.")
    parser.add_argument("--detect", action="store_true", help="Print detected language.")
    parser.add_argument("--transliterate", action="store_true", help="Transliterate Banglish -> Bangla.")
    parser.add_argument("--normalize", action="store_true", help="Normalize Bangla text.")
    parser.add_argument("--query", action="store_true", help="Normalize as a search query.")
    parser.add_argument("--both", action="store_true", help="With --query, print both scripts.")
    args = parser.parse_args(argv)

    if not args.text:
        parser.print_help()
        return 1

    if args.detect:
        print(detect(args.text).language)
        return 0
    if args.transliterate:
        print(transliterate(args.text))
        return 0
    if args.normalize:
        print(normalize(args.text))
        return 0
    if args.query:
        result = normalize_query(args.text, return_both=args.both)
        if isinstance(result, tuple):
            print(result[0])
            print(result[1])
        else:
            print(result)
        return 0

    # Default: transliterate then normalize.
    print(normalize(transliterate(args.text)))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv[1:]))
