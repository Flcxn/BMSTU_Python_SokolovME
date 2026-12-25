"""tests/test_lexer.py — автоматические тесты лексера (pytest и прямой запуск)."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lexer import Lexer

TESTS_DIR = Path(__file__).resolve().parent


def test_positive_01_full_program() -> None:
    src = (TESTS_DIR / "positive_01.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert toks[0].type == "KW" and toks[0].value == "программа"
    assert toks[-2].type == "KW" and toks[-2].value == "конец"
    assert toks[-1].type == "EOF"


def test_positive_02_numbers_all_bases() -> None:
    src = (TESTS_DIR / "positive_02.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    vals = [(t.type, t.value) for t in toks[:-1]]
    assert vals == [
        ("INT", "0"),
        ("INT", "42"),
        ("INT", "0x1F"),
        ("INT", "0b1010"),
        ("FLOAT", "3.14"),
        ("FLOAT", "1e-5"),
        ("FLOAT", "2.5E+3"),
    ]


def test_positive_03_strings_and_escapes() -> None:
    src = (TESTS_DIR / "positive_03.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert toks[0].type == "STR" and toks[0].value == 'привет\n\t"мир"\\'


def test_positive_04_heredoc_multiline() -> None:
    src = (TESTS_DIR / "positive_04.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert toks[0].type == "ID" and toks[0].value == "текст"
    assert toks[2].type == "HEREDOC"
    assert "\n" in toks[2].value
    assert '""' in toks[2].value and "'" in toks[2].value


def test_positive_05_heredoc_empty_after_id() -> None:
    src = (TESTS_DIR / "positive_05.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert [(t.type, t.value) for t in toks[:-1]] == [
        ("ID", "another"),
        ("HEREDOC", ""),
    ]


def test_positive_06_operators_and_separators() -> None:
    src = (TESTS_DIR / "positive_06.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    ops = [t.value for t in toks if t.type == "OP"]
    seps = [t.value for t in toks if t.type == "SEP"]
    assert ops == ["==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++", "+", "-", "*", "/", "%", "!"]
    assert seps == ["(", ")", "{", "}", "[", "]", ",", ";", ".", ":"]


def test_positive_07_comments_skipped() -> None:
    src = (TESTS_DIR / "positive_07.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert [(t.type, t.value, t.line) for t in toks[:-1]] == [
        ("ID", "a", 1),
        ("OP", "=", 1),
        ("INT", "1", 1),
        ("ID", "b", 4),
        ("OP", "=", 4),
        ("INT", "2", 4),
    ]


def test_positive_08_booleans_and_keywords() -> None:
    src = (TESTS_DIR / "positive_08.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert [(t.type, t.value) for t in toks[:-1]] == [
        ("KW", "функция"),
        ("KW", "если"),
        ("BOOL", "истина"),
        ("KW", "иначе"),
        ("BOOL", "ложь"),
        ("KW", "возврат"),
    ]


def test_positive_09_int_followed_by_id() -> None:
    src = (TESTS_DIR / "positive_09.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert [(t.type, t.value) for t in toks[:-1]] == [
        ("INT", "123"),
        ("ID", "abc"),
    ]


def test_positive_10_tab_coordinates() -> None:
    src = (TESTS_DIR / "positive_10.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert not errs
    assert toks[0].line == 1 and toks[0].col == 5  # после 1 табуляции шириной 4


def test_negative_01_unclosed_heredoc() -> None:
    src = (TESTS_DIR / "negative_01.src").read_text(encoding="utf-8")
    _, errs = Lexer(src).tokenize()
    assert len(errs) == 1 and "незакрытая тройная строка" in errs[0].msg
    assert (errs[0].line, errs[0].col) == (1, 5)


def test_negative_02_two_closing_quotes_heredoc() -> None:
    src = (TESTS_DIR / "negative_02.src").read_text(encoding="utf-8")
    _, errs = Lexer(src).tokenize()
    assert len(errs) == 1 and "незакрытая тройная строка" in errs[0].msg


def test_negative_03_five_quotes_after_id() -> None:
    src = (TESTS_DIR / "negative_03.src").read_text(encoding="utf-8")
    toks, errs = Lexer(src).tokenize()
    assert toks[0].type == "ID" and toks[0].value == "another"
    assert len(errs) == 1 and "незакрытая тройная строка" in errs[0].msg


def test_negative_04_bad_hex_and_exponent() -> None:
    src = (TESTS_DIR / "negative_04.src").read_text(encoding="utf-8")
    _, errs = Lexer(src).tokenize()
    assert len(errs) == 2
    assert "0x" in errs[0].msg and "экспоненте" in errs[1].msg


def test_negative_05_unclosed_comment_and_unknown_char() -> None:
    src = (TESTS_DIR / "negative_05.src").read_text(encoding="utf-8")
    _, errs = Lexer(src).tokenize()
    assert len(errs) == 2
    assert "недопустимый символ" in errs[0].msg
    assert "блочный комментарий" in errs[1].msg


def test_negative_06_bad_escape_and_newline_in_string() -> None:
    src = (TESTS_DIR / "negative_06.src").read_text(encoding="utf-8")
    _, errs = Lexer(src).tokenize()
    assert len(errs) == 2
    assert "escape" in errs[0].msg
    assert "перевод строки" in errs[1].msg


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in tests:
        fn()
        print(f"PASS  {fn.__name__}")
    print(f"Итого пройдено тестов: {len(tests)}/{len(tests)}")
