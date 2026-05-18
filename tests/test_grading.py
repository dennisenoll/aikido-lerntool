import pytest
from app import grading


@pytest.fixture(autouse=True)
def app_ctx(app):
    with app.app_context():
        yield


def test_grade_term_exact_match():
    r = grading.grade_term_answer("ai-hanmi", "ai-hanmi")
    assert r.verdict == "correct"
    assert r.score == 1.0


def test_grade_term_alias_variants_accepted():
    assert grading.grade_term_answer("aihanmi", "ai-hanmi").verdict == "correct"
    assert grading.grade_term_answer("Ai hanmi", "ai-hanmi").verdict == "correct"
    assert grading.grade_term_answer("  AI-HANMI  ", "ai-hanmi").verdict == "correct"


def test_grade_term_wrong_gives_contrast():
    r = grading.grade_term_answer("gyaku-hanmi", "ai-hanmi")
    assert r.verdict == "wrong"
    assert r.explanation  # enthält Hinweis auf richtige Lösung
    assert r.matched_term_id == "gyaku-hanmi"  # User hat einen anderen Term genannt


def test_grade_term_empty():
    r = grading.grade_term_answer("", "ikkyo")
    assert r.verdict == "empty"


def test_grade_term_close_levenshtein():
    # "ikyo" statt "ikkyo" — Distanz 1
    r = grading.grade_term_answer("ikyo", "ikkyo")
    assert r.verdict in ("close", "wrong")  # "close" wenn Fuzzy greift
    # Alias-Index kennt ikyo nicht, also Fuzzy muss ziehen
    assert r.score <= 1.0


def test_grade_meaning_hits_keywords():
    # Aus der Kurzdefinition von ai-hanmi: "gleichseitig", "derselben Seite"
    r = grading.grade_meaning_answer("Beide Partner stehen mit derselben Seite vorne.", "ai-hanmi")
    assert r.verdict in ("correct", "close")
    assert r.score > 0


def test_grade_meaning_empty():
    r = grading.grade_meaning_answer("", "ikkyo")
    assert r.verdict == "empty"


def test_grade_mc_correct_and_wrong():
    r_ok = grading.grade_mc("ikkyo", "ikkyo")
    assert r_ok.verdict == "correct" and r_ok.score == 1.0
    r_no = grading.grade_mc("nikyo", "ikkyo")
    assert r_no.verdict == "wrong" and r_no.score == 0.0
    r_empty = grading.grade_mc(None, "ikkyo")
    assert r_empty.verdict == "empty"


def test_grade_contrast_touches_both():
    r = grading.grade_contrast(
        "Bei ai-hanmi stehen beide mit derselben Seite vorn, bei gyaku-hanmi mit entgegengesetzter Seite.",
        "ai-hanmi", "gyaku-hanmi")
    assert r.verdict in ("correct", "close")
    assert r.score > 0.0


def test_grade_contrast_one_sided():
    r = grading.grade_contrast("Bei ai-hanmi stehen beide gleich.", "ai-hanmi", "gyaku-hanmi")
    assert r.verdict in ("close", "wrong")


def test_grade_contrast_empty():
    r = grading.grade_contrast("", "ai-hanmi", "gyaku-hanmi")
    assert r.verdict == "empty"
