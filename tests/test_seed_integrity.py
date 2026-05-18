"""Integritätstests für die Seed-Daten: kein Eintrag darf kaputte Referenzen haben."""
import pytest
from app import data as appdata


@pytest.fixture(autouse=True)
def app_ctx(app):
    with app.app_context():
        yield


def test_all_terms_have_id_term_category_level():
    for t in appdata.all_terms():
        assert t.get("id"), f"Term ohne id: {t}"
        assert t.get("term"), f"Term ohne term: {t['id']}"
        assert t.get("category"), f"Term ohne category: {t['id']}"
        assert t.get("level") is not None, f"Term ohne level: {t['id']}"
        assert t.get("short_definition_de"), f"Term ohne short_definition_de: {t['id']}"


def test_ids_are_unique():
    ids = [t["id"] for t in appdata.all_terms()]
    assert len(ids) == len(set(ids)), "Duplikate in term.id"


def test_contrast_and_confusion_ids_resolve():
    all_ids = {t["id"] for t in appdata.all_terms()}
    for t in appdata.all_terms():
        for ref in (t.get("contrast_terms") or []):
            assert ref in all_ids, f"{t['id']}.contrast_terms -> unbekannt: {ref}"
        for ref in (t.get("common_confusions") or []):
            assert ref in all_ids, f"{t['id']}.common_confusions -> unbekannt: {ref}"


def test_confusion_pairs_resolve_both_sides():
    all_ids = {t["id"] for t in appdata.all_terms()}
    for p in appdata.confusion_pairs():
        assert p["a"] in all_ids, f"confusion_pair a={p['a']} unbekannt"
        assert p["b"] in all_ids, f"confusion_pair b={p['b']} unbekannt"
        assert p.get("reason"), f"pair {p} ohne reason"


def test_source_refs_resolve():
    idx = appdata.sources_index()
    for t in appdata.all_terms():
        for ref in (t.get("sources") or []):
            if isinstance(ref, str):
                assert ref in idx, f"{t['id']} verweist auf unbekannte Quelle '{ref}'"


def test_alias_index_resolves_every_term():
    idx = appdata.alias_index()
    for t in appdata.all_terms():
        assert t["id"] in idx.values(), f"{t['id']} nicht im Alias-Index"


def test_categories_are_known():
    known = {"role", "stance", "orientation", "direction", "movement", "attack",
             "grip", "technique", "principle", "ukemi", "weapon", "training-form",
             "body-part", "meta"}
    unknown = []
    for t in appdata.all_terms():
        if t["category"] not in known:
            unknown.append(f"{t['id']}:{t['category']}")
    assert not unknown, f"Unbekannte Kategorien: {unknown}"


def test_levels_are_1_to_7():
    for t in appdata.all_terms():
        assert 1 <= t["level"] <= 7, f"{t['id']} Stufe {t['level']}"


def test_confidence_values_are_known():
    for t in appdata.all_terms():
        assert t.get("confidence") in {"high", "medium", "low"}, f"{t['id']}: {t.get('confidence')}"


def test_coverage_priority_terms_present():
    """Alle Prio-A-Begriffe aus dem Auftrag müssen vorhanden sein."""
    required = [
        "uke", "nage", "migi", "hidari", "hanmi", "ai-hanmi", "gyaku-hanmi", "kamae",
        "mae", "ushiro", "omote", "ura", "ma-ai",
        "tai-sabaki", "irimi", "tenkan", "tai-no-henko", "tsugi-ashi", "ayumi-ashi",
        "katate-dori", "morote-dori", "ryote-dori", "kata-dori", "mune-dori",
        "shomen-uchi", "yokomen-uchi", "tsuki",
        "ushiro-ryote-dori", "ushiro-eri-dori", "ushiro-kubi-shime",
        "ikkyo", "nikyo", "sankyo", "yonkyo", "gokyo",
        "shiho-nage", "irimi-nage", "kote-gaeshi", "kaiten-nage", "kokyu-nage",
        "tenchi-nage", "sumi-otoshi", "aiki-otoshi",
        "kokyu", "kuzushi", "awase", "zanshin", "ki",
        "ukemi", "mae-ukemi", "ushiro-ukemi",
        "bokken", "jo", "tanto", "suburi",
    ]
    missing = [r for r in required if appdata.term_by_id(r) is None]
    assert not missing, f"Fehlende Priorität-A-Begriffe: {missing}"
