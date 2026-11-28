"""Tests for CLI batch mode, digit control and version output."""

from __future__ import annotations

import io
import sys

import pytest

from banglish_normalizer.cli import build_parser, main


def test_parser_exposes_new_flags() -> None:
    options = {option for action in build_parser()._actions for option in action.option_strings}
    assert {"--stdin", "--digits", "--version"} <= options


def test_version_exits_zero(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert "banglish-normalizer 0.1.0" in capsys.readouterr().out


def test_normalize_digit_mode(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--normalize", "--digits", "ascii", "অর্ডার ১২৩"]) == 0
    assert capsys.readouterr().out.strip() == "অর্ডার 123"


def test_default_mode_honours_digit_flag(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--digits", "keep", "KI ১২৩"]) == 0
    assert capsys.readouterr().out.strip() == "কি ১২৩"


def test_stdin_batch_mode(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("KI KMN\n\nbhalo\n"))
    assert main(["--stdin"]) == 0
    assert capsys.readouterr().out.splitlines() == ["কি কেমন", "ভালো"]


def test_stdin_batch_with_detect(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("bhalo\nআমি\n"))
    assert main(["--stdin", "--detect"]) == 0
    assert capsys.readouterr().out.splitlines() == ["banglish", "bn"]


def test_stdin_with_only_blank_lines_fails(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("\n  \n"))
    assert main(["--stdin"]) == 1
    assert capsys.readouterr().out == ""
