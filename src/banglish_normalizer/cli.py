"""Command-line interface for banglish-normalizer."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from . import __version__
from .api import detect, normalize, normalize_query, transliterate


def _render(text: str, args: argparse.Namespace) -> str | tuple[str, ...]:
    """Apply the selected operation to one input string."""
    if args.detect:
        return detect(text).language
    if args.transliterate:
        return transliterate(text)
    if args.normalize:
        return normalize(text, digits_to=args.digits)
    if args.query:
        result = normalize_query(text, return_both=args.both)
        return result if isinstance(result, tuple) else (result,)
    return normalize(transliterate(text), digits_to=args.digits)


def _emit(result: str | tuple[str, ...]) -> None:
    if isinstance(result, tuple):
        for line in result:
            print(line)
    else:
        print(result)


def build_parser() -> argparse.ArgumentParser:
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
    parser.add_argument(
        "--digits",
        choices=("bn", "ascii", "keep"),
        default="bn",
        help="Digit conversion for --normalize and the default mode (default: bn).",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Process one input line per line from standard input.",
    )
    parser.add_argument("--version", action="version", version=f"banglish-normalizer {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.stdin:
        processed = 0
        for line in sys.stdin:
            text = line.rstrip("\r\n")
            if not text.strip():
                continue
            _emit(_render(text, args))
            processed += 1
        return 0 if processed else 1

    if not args.text:
        parser.print_help()
        return 1

    _emit(_render(args.text, args))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv[1:]))
