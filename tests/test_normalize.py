from app.normalize import normalize_answer, is_close, levenshtein, strip_diacritics


def test_normalize_strips_case_and_whitespace():
    assert normalize_answer("  Ai-Hanmi ") == "aihanmi"
    assert normalize_answer("Ai hanmi") == "aihanmi"
    assert normalize_answer("ai_hanmi") == "aihanmi"
    assert normalize_answer("AIHANMI") == "aihanmi"


def test_normalize_strips_diacritics():
    assert normalize_answer("kokyū") == "kokyu"
    assert normalize_answer("JŌ") == "jo"


def test_normalize_strips_parens():
    assert normalize_answer("kokyu (Atmung)") == "kokyu"


def test_normalize_empty():
    assert normalize_answer("") == ""
    assert normalize_answer(None) == ""


def test_levenshtein_basic():
    assert levenshtein("ikkyo", "ikkyo") == 0
    assert levenshtein("ikkyo", "ikyo") == 1
    assert levenshtein("shomen", "schomen") == 1


def test_is_close_for_short_tokens():
    assert is_close("ikkyo", "ikyo") is True
    assert is_close("nikkyo", "ikkyo") is True  # distance 1
    assert is_close("foo", "bar") is False


def test_strip_diacritics_various():
    assert strip_diacritics("ō") == "o"
    assert strip_diacritics("café") == "cafe"
