"""Edge cases for normalization, detection, query and CLI surfaces."""

from __future__ import annotations

import pytest

from banglish_normalizer import detect, normalize, normalize_query, transliterate
from banglish_normalizer.cli import main


class TestNormalize:
    def test_nfc_composition(self) -> None:
        decomposed = "ক" + "\u0344"
        assert normalize(decomposed) == normalize("ক\u0344")

    def test_ascii_digits_default_to_bangla(self) -> None:
        assert normalize("Order 123") == "Order ১২৩"

    def test_bangla_digits_to_ascii(self) -> None:
        assert normalize("অর্ডার ১২৩", digits_to="ascii") == "অর্ডার 123"

    def test_keep_digits(self) -> None:
        assert normalize("mixed ১২ and 34", digits_to="keep") == "mixed ১২ and 34"

    def test_invalid_digits_mode_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="digits_to"):
            normalize("123", digits_to="roman")  # type: ignore[arg-type]

    def test_long_zwj_runs_collapse_to_one(self) -> None:
        assert normalize("ক\u200d\u200d\u200d\u200dখ") == "ক\u200dখ"

    def test_zwj_next_to_spaces_is_removed(self) -> None:
        assert normalize("আমি \u200d ভালো \u200d আছি") == "আমি ভালো আছি"

    def test_zero_width_space_removed_but_zwnj_preserved(self) -> None:
        assert normalize("a\u200bb") == "ab"
        assert normalize("ণ\u200c") == "ণ\u200c"

    def test_whitespace_runs_are_normalised(self) -> None:
        assert normalize("  bhalo   kemon\n\n\n\ntha  ") == "bhalo kemon\n\ntha"


class TestPhraseLexicon:
    def test_single_token_phrase_is_looked_up(self) -> None:
        assert transliterate("asalamualaikum") == "আসসালামু আলাইকুম"

    def test_two_token_phrase_keeps_surrounding_punctuation(self) -> None:
        assert transliterate("dui, ta!") == "দুইটা!"
        assert transliterate("(koto tuku)?") == "(কতটুকু)?"

    def test_non_letter_tokens_pass_through(self) -> None:
        assert transliterate("123 !!! আমি") == "123 !!! আমি"


class TestDetect:
    def test_empty_text_defaults_to_english(self) -> None:
        result = detect("")
        assert result.language == "en"
        assert result.tokens == ()

    def test_punctuation_only_tokens_are_english(self) -> None:
        result = detect("!!! 123")
        assert result.language == "en"
        assert [token.language for token in result.tokens] == ["en", "en"]

    def test_pure_bangla_and_pure_banglish(self) -> None:
        assert detect("আমি ভালো").language == "bn"
        assert detect("bhalo kemon").language == "banglish"

    def test_code_switched_sentence_is_mixed(self) -> None:
        result = detect("আমি কেমন আছি amar pon")
        assert result.language == "mixed"
        assert [token.language for token in result.tokens] == [
            "bn", "bn", "bn", "banglish", "en",
        ]

    def test_mixed_script_token_is_banglish(self) -> None:
        result = detect("Banglaবাংলা")
        assert result.tokens[0].language == "banglish"

    def test_trailing_question_mark_does_not_hide_banglish(self) -> None:
        result = detect("kemon?")
        assert result.language == "banglish"
        assert [token.token for token in result.tokens] == ["kemon?"]

    def test_sentence_punctuation_does_not_create_false_mixed_label(self) -> None:
        assert detect("ami bhalo achi.").language == "banglish"
        assert detect('"bhalo"').language == "banglish"


class TestQuery:
    def test_return_both_scripts(self) -> None:
        assert normalize_query("KI KMN ১২৩", return_both=True) == ("কি কেমন ১২৩", "ki kmn 123")

    def test_single_form_matches_bangla_half(self) -> None:
        assert normalize_query("KI KMN ১২৩") == normalize_query("KI KMN ১২৩", return_both=True)[0]

    def test_whitespace_is_collapsed_before_transliteration(self) -> None:
        assert normalize_query("  bhalo   kemon  ") == transliterate("bhalo kemon")


class TestCli:
    def test_no_text_prints_help_and_fails(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main([]) == 1
        assert "usage:" in capsys.readouterr().out.lower()

    def test_default_transliterates_and_normalises(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["KI KMN"]) == 0
        assert capsys.readouterr().out.strip() == "কি কেমন"

    def test_detect_flag(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["--detect", "bhalo"]) == 0
        assert capsys.readouterr().out.strip() == "banglish"

    def test_query_both_prints_two_lines(self, capsys: pytest.CaptureFixture[str]) -> None:
        assert main(["--query", "--both", "KI ১২৩"]) == 0
        assert capsys.readouterr().out.splitlines() == ["কি ১২৩", "ki 123"]
