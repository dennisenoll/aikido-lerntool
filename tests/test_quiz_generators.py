import pytest
from app import quiz


@pytest.fixture(autouse=True)
def app_ctx(app):
    with app.app_context():
        yield


def test_generate_all_modes():
    modes = ["meaning_to_term", "term_to_meaning", "mc_meaning_to_term",
             "mc_term_to_meaning", "contrast", "scenario", "lr_drill", "true_false"]
    for m in modes:
        q = quiz.generate(m)
        assert q["mode"] == m
        assert q["prompt"]
        if m.startswith("mc_") or m in ("lr_drill",):
            assert q.get("options") and len(q["options"]) >= 2
        if m == "contrast":
            assert "expected_pair" in q and len(q["expected_pair"]) == 2
        if m == "true_false":
            assert "expected_truth" in q


def test_mc_options_include_correct():
    for _ in range(10):
        q = quiz.generate("mc_meaning_to_term")
        ids = [o["id"] for o in q["options"]]
        assert q["expected_term_id"] in ids


def test_mixed_session_produces_valid_mode():
    for _ in range(10):
        q = quiz.mixed_session_question()
        assert q["mode"] in quiz.GENERATORS or q["mode"] == "mixed"


def test_lr_drill_always_two_options():
    for _ in range(10):
        q = quiz.generate("lr_drill")
        assert len(q["options"]) == 2


def test_level_filter_reduces_pool():
    for _ in range(10):
        q = quiz.generate("meaning_to_term", level=1)
        # Die Frage bezieht sich auf einen Term — holen wir ihn
        from app import data as appdata
        t = appdata.term_by_id(q["expected_term_id"])
        assert t and t["level"] == 1


def test_unknown_mode_raises():
    with pytest.raises(ValueError):
        quiz.generate("nope")
